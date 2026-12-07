"""Prepare ADF invoice sources; no model or SQL calls."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import tempfile
import zipfile
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path, PurePosixPath
from typing import Callable, Literal, Optional
from urllib.parse import quote, unquote, urlparse

from pydantic import Field

from ..adapters.abbyy import _csv_rows
from .demo_v2_contracts import DemoWorkflowRequest, InvoicePackageReference
from .demo_v2_job import _credential, _is_windows_path, _write_json
from .demo_v2_normalization import (
    ExcludedLedgerRecord, NormalizationModel, NormalizationStatus, NormalizedInvoicePackage,
    normalize_abbyy_for_demo_v2, normalize_jc_workbook,
)


SOURCE_FILES = (
    "Bruegmann  - INV1262027.pdf-135d03ac-3598-498a-83fe-d273d046bfea.zip",
    "Kimley Hor - 36764068GRP005.pdf-58aceec5-f35a-48a7-8faa-2f1a195af203.zip",
    "JC2000A07465-Ariba.xlsx",
    "JC2000A07814 - Ariba+Proj.tool.xlsx",
)
MAX_SOURCE_BYTES = 20 * 1024 * 1024
MAX_ARCHIVE_BYTES = 64 * 1024 * 1024
MAX_ARCHIVE_MEMBERS = 512
REGIONAL_FOLDERS = ("eur", "na")


class IntakeSourceMember(NormalizationModel):
    name: str
    uri: str
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    byte_count: int = Field(gt=0)
    role: Literal[
        "INVOICE_HEADER_EXPORT", "CHARGE_LINE_EXPORT", "PO_REFERENCE", "TAX_REFERENCE",
        "SUPPORTING_CSV", "OCR_JSON", "PAGE_IMAGE", "PDF_EVIDENCE", "UNCLASSIFIED",
    ] = "UNCLASSIFIED"
    table_row_count: Optional[int] = Field(default=None, ge=0)
    supporting_records: list[dict[str, Optional[str]]] = Field(default_factory=list)


class IntakeSource(NormalizationModel):
    file_name: str
    uri: str
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    byte_count: int = Field(gt=0)
    format: Literal["ABBYY_ZIP", "JC_WORKBOOK"]
    package_ids: list[str]
    classification_uri: Optional[str] = None
    original_members: list[IntakeSourceMember] = Field(default_factory=list)


class IntakeManifest(NormalizationModel):
    schema_version: Literal["1.0-capex-adf-intake"] = "1.0-capex-adf-intake"
    stage: Literal["INPUTS_PREPARED"] = "INPUTS_PREPARED"
    workflow_run_id: str
    created_at_utc: datetime
    sources: list[IntakeSource]
    request_uri: str
    package_count: int
    line_count: int
    excluded_record_count: int
    review_required_package_count: int
    model_calls: Literal[0] = 0
    sql_writes: Literal[0] = 0
    business_approved: Literal[False] = False


def _reconcile_ledger_invoices(
    packages: list[NormalizedInvoicePackage], sources: list[IntakeSource],
    artifacts: list[tuple[str, dict]],
) -> tuple[list[NormalizedInvoicePackage], int]:
    pdf_ids = {
        package_id for source in sources
        if any(member.role == "PDF_EVIDENCE" for member in source.original_members)
        for package_id in source.package_ids
    }

    def identity(package: NormalizedInvoicePackage) -> tuple[str, str, str, str]:
        return (
            package.invoice_number or "", " ".join(package.vendor_name.casefold().split()),
            package.currency or "", package.country_region.casefold().strip(),
        )

    primary = {package.package_id: package for package in packages if package.package_id in pdf_ids}
    removed = {}
    for ledger in packages:
        if ledger.source.source_system != "JDE_PROJECT_ACCOUNTING" or not ledger.invoice_number:
            continue
        matches = [
            invoice for invoice in primary.values()
            if identity(invoice) == identity(ledger)
            and Decimal(str(invoice.invoice_total)) == Decimal(str(ledger.invoice_total))
        ]
        if len(matches) > 1:
            raise ValueError("Ledger invoice matches multiple original PDFs; source reconciliation is required.")
        if not matches:
            continue
        invoice = matches[0]
        previous = json.loads(invoice.source_references.get("intake:supportingLedgerInvoices", "[]"))
        previous.append(ledger.model_dump(mode="json", by_alias=True))
        primary[invoice.package_id] = invoice.model_copy(update={"source_references": {
            **invoice.source_references,
            "intake:supportingLedgerInvoices": json.dumps(previous),
            "intake:ledgerReconciliation": (
                "Same original invoice number, supplier, region, currency and total. "
                "Ledger is supporting evidence, not another invoice or additional spend. "
                "No invoice PO, line allocation or accounting approval is inferred."
            ),
        }})
        removed[ledger.package_id] = ledger
    for index, source in enumerate(sources):
        matched = [removed[key] for key in source.package_ids if key in removed]
        if not matched:
            continue
        sources[index] = source.model_copy(update={
            "package_ids": [key for key in source.package_ids if key not in removed],
        })
        for uri, document in artifacts:
            if uri == source.classification_uri:
                document["packages"] = [
                    item for item in document["packages"] if item["packageId"] not in removed
                ]
                document["excludedRecords"].extend(
                    ExcludedLedgerRecord(
                        record_id=ledger.invoice_id, transaction_type="AI",
                        currency=ledger.currency, amount=ledger.invoice_total,
                        reason="Matched original PDF invoice retained; ledger reference excluded from additional spend.",
                    ).model_dump(mode="json", by_alias=True) for ledger in matched
                )
    return [
        primary.get(package.package_id, package)
        for package in packages if package.package_id not in removed
    ], len(removed)


def _validate_base(base: str) -> None:
    if _is_windows_path(base):
        return
    parsed = urlparse(base)
    if not parsed.scheme:
        return
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or not parsed.hostname.endswith(".blob.core.windows.net")
        or parsed.username is not None
        or parsed.password is not None
        or parsed.port is not None
        or parsed.query
        or parsed.fragment
        or not parsed.path.strip("/")
    ):
        raise ValueError("Use a local directory or an HTTPS Azure Blob base URI without SAS credentials.")


def _join(base: str, *parts: str) -> str:
    if not _is_windows_path(base) and urlparse(base).scheme == "https":
        return base.rstrip("/") + "/" + "/".join(quote(part, safe="") for part in parts)
    return str(Path(base).joinpath(*parts))


def read_source(uri: str) -> bytes:
    if not _is_windows_path(uri) and urlparse(uri).scheme == "https":
        from azure.core import MatchConditions
        from azure.storage.blob import BlobClient

        with BlobClient.from_blob_url(uri, credential=_credential()) as blob:
            properties = blob.get_blob_properties()
            if not 0 < properties.size <= MAX_SOURCE_BYTES:
                raise ValueError(f"Source must be between 1 byte and {MAX_SOURCE_BYTES} bytes: {uri}")
            return blob.download_blob(
                etag=properties.etag, match_condition=MatchConditions.IfNotModified,
            ).readall()
    path = Path(uri)
    if not 0 < path.stat().st_size <= MAX_SOURCE_BYTES:
        raise ValueError(f"Source must be between 1 byte and {MAX_SOURCE_BYTES} bytes: {uri}")
    return path.read_bytes()


def _validate_archive(data: bytes, name: str) -> None:
    if not 0 < len(data) <= MAX_SOURCE_BYTES:
        raise ValueError(f"Source exceeds the size limit or is empty: {name}")
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            members = archive.infolist()
            if not members or len(members) > MAX_ARCHIVE_MEMBERS:
                raise ValueError(f"Invalid archive member count: {name}")
            if sum(member.file_size for member in members) > MAX_ARCHIVE_BYTES:
                raise ValueError(f"Archive exceeds the uncompressed size limit: {name}")
            names = [member.filename.replace("\\", "/") for member in members]
            if len(names) != len(set(names)):
                raise ValueError(f"Archive contains duplicate member names: {name}")
            for member, member_name in zip(members, names):
                path = PurePosixPath(member_name)
                if path.is_absolute() or ".." in path.parts or ":" in member_name or member.flag_bits & 1:
                    raise ValueError(f"Unsafe or encrypted archive member in {name}")
    except zipfile.BadZipFile as exc:
        raise ValueError(f"Source is not a valid unencrypted ZIP/XLSX archive: {name}") from exc


def _write_artifact(uri: str, document: object) -> None:
    _write_json(uri, document, exclusive=True)


def _list_source_files(base: str) -> list[str]:
    _validate_base(base)
    if not _is_windows_path(base) and urlparse(base).scheme == "https":
        from azure.storage.blob import ContainerClient

        parsed = urlparse(base)
        container, folder = parsed.path.lstrip("/").split("/", 1)
        prefix = unquote(folder).rstrip("/") + "/"
        with ContainerClient(
            account_url=f"{parsed.scheme}://{parsed.netloc}",
            container_name=unquote(container), credential=_credential(),
        ) as client:
            blobs = list(client.list_blobs(name_starts_with=prefix))
            return sorted(
                blob.name[len(prefix):] for blob in blobs
                if blob.name[len(prefix):] and not blob.name.endswith("/")
                and not (
                    blob.size == 0 and any(other.name.startswith(blob.name + "/") for other in blobs)
                )
            )
    return sorted(path.relative_to(base).as_posix() for path in Path(base).rglob("*") if path.is_file())


def write_source_archive(uri: str, data: bytes) -> None:
    if not _is_windows_path(uri) and urlparse(uri).scheme == "https":
        from azure.storage.blob import BlobClient, ContentSettings

        with BlobClient.from_blob_url(uri, credential=_credential()) as blob:
            blob.upload_blob(data, overwrite=False, content_settings=ContentSettings(content_type="application/zip"))
    else:
        path = Path(uri)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(data)


def _prepare_source_groups(
    selected: list[tuple[str, str]], run_uri: str, read: Callable[[str], bytes],
    write_archive: Callable[[str, bytes], None],
) -> list[tuple[str, str, bytes | None, list[IntakeSourceMember]]]:
    standalone = [(name, uri, None, []) for name, uri in selected if name.lower().endswith((".zip", ".xlsx"))]
    loose = [(name, uri) for name, uri in selected if not name.lower().endswith((".zip", ".xlsx"))]
    headers = [name for name, _ in loose if name.lower().endswith(".csv")
               and "non-trade invoices" in PurePosixPath(name).name.casefold()]
    roots = [PurePosixPath(name).parent for name in headers]
    if len(roots) != len(set(roots)):
        raise ValueError("Multiple invoice headers in one source folder; PDF association requires review.")
    groups: dict[PurePosixPath, list[tuple[str, str]]] = {root: [] for root in roots}
    for name, uri in loose:
        if not name.lower().endswith((".pdf", ".csv", ".json", ".jpg")):
            raise ValueError(f"Unsupported invoice source: {uri}")
        matches = [root for root in roots if PurePosixPath(name).is_relative_to(root)]
        if not matches:
            raise ValueError(f"Unsupported invoice source: loose source has no matching ABBYY header: {uri}")
        root = max(matches, key=lambda value: len(value.parts))
        groups[root].append((name, uri))
    output = list(standalone)
    for index, (root, entries) in enumerate(sorted(groups.items()), start=1):
        if sum(name.lower().endswith(".pdf") for name, _ in entries) > 1:
            raise ValueError(f"Multiple original PDFs in one export folder; association requires review: {root}")
        if sum(PurePosixPath(name).name.startswith("Line Items_") and name.lower().endswith(".csv")
               for name, _ in entries) != 1:
            raise ValueError(f"Source folder requires exactly one Line Items CSV: {root}")
        members = []
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, uri in sorted(entries):
                data = read(uri)
                if not 0 < len(data) <= MAX_SOURCE_BYTES:
                    raise ValueError(f"Source is empty or exceeds the size limit: {uri}")
                member = PurePosixPath(name).relative_to(root).as_posix()
                archive.writestr(member, data)
                members.append(IntakeSourceMember(
                    name=member, uri=uri, sha256=hashlib.sha256(data).hexdigest(), byte_count=len(data),
                ))
        name = f"source-export-{index:03d}.zip"
        data = stream.getvalue()
        _validate_archive(data, name)
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            classified_members = []
            for original in members:
                basename = PurePosixPath(original.name).name.casefold()
                role = "PDF_EVIDENCE"
                row_count = None
                records: list[dict[str, Optional[str]]] = []
                if basename.endswith(".csv"):
                    rows, columns = _csv_rows(archive, original.name, max_csv_bytes=MAX_SOURCE_BYTES)
                    if any(None in row for row in rows):
                        raise ValueError(f"Supporting CSV has extra values beyond its header: {original.uri}")
                    row_count = len(rows)
                    role = (
                        "INVOICE_HEADER_EXPORT" if "non-trade invoices" in basename else
                        "CHARGE_LINE_EXPORT" if basename.startswith("line items_") else
                        "PO_REFERENCE" if basename.startswith("purchase order_") else
                        "TAX_REFERENCE" if basename.startswith("tax") else "SUPPORTING_CSV"
                    )
                    if role not in {"INVOICE_HEADER_EXPORT", "CHARGE_LINE_EXPORT"}:
                        records = [{column: row.get(column) for column in columns} for row in rows]
                elif basename.endswith(".json"):
                    role = "OCR_JSON"
                elif basename.endswith(".jpg"):
                    role = "PAGE_IMAGE"
                classified_members.append(IntakeSourceMember.model_validate({
                    **original.model_dump(), "role": role, "table_row_count": row_count,
                    "supporting_records": records,
                }))
            members = classified_members
        uri = _join(run_uri, "source-archives", name)
        write_archive(uri, data)
        output.append((name, uri, data, members))
    return output


def prepare_intake(
    *,
    input_base_uri: str,
    output_base_uri: str,
    workflow_run_id: str,
    policy_version: str,
    model_deployment: str = "gpt-5.1",
    regional_inputs: bool = False,
    created_at_utc: Optional[datetime] = None,
    read: Callable[[str], bytes] = read_source,
    write: Callable[[str, object], None] = _write_artifact,
    write_archive: Callable[[str, bytes], None] = write_source_archive,
) -> IntakeManifest:
    """Normalize sources and publish the ready manifest only after every artifact."""
    for base in (input_base_uri, output_base_uri):
        _validate_base(base)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}", workflow_run_id):
        raise ValueError("workflowRunId must be a safe, unique run-directory name of at most 128 characters.")
    created = created_at_utc or datetime.now(timezone.utc)
    if created.tzinfo is None or created.utcoffset() != timezone.utc.utcoffset(created):
        raise ValueError("createdAtUtc must include a UTC offset.")
    selected = [
        (f"{region}/{name}", _join(input_base_uri, region, name))
        for region in REGIONAL_FOLDERS
        for name in _list_source_files(_join(input_base_uri, region))
    ] if regional_inputs else [(name, _join(input_base_uri, name)) for name in SOURCE_FILES]
    if not selected:
        raise ValueError("No invoice files found in the eur and na input folders.")
    for name, uri in selected:
        if PurePosixPath(name).is_absolute() or ".." in PurePosixPath(name).parts or "\\" in name or ":" in name:
            raise ValueError(f"Unsafe invoice source filename: {name}")
        if not regional_inputs and not name.lower().endswith((".zip", ".xlsx")):
            raise ValueError(
                f"Unsupported invoice source: {uri}. Intake requires ABBYY ZIP or JC XLSX; "
                "other formats require an agreed source adapter."
            )
    run_uri = _join(output_base_uri, workflow_run_id)
    grouped = _prepare_source_groups(selected, run_uri, read, write_archive) if regional_inputs else [
        (name, uri, None, []) for name, uri in selected
    ]
    packages: list[NormalizedInvoicePackage] = []
    sources: list[IntakeSource] = []
    artifacts: list[tuple[str, object]] = []
    excluded_count = 0
    with tempfile.TemporaryDirectory(prefix="capex-intake-") as directory:
        for index, (name, uri, prepared, original_members) in enumerate(grouped, start=1):
            data = prepared if prepared is not None else read(uri)
            _validate_archive(data, name)
            digest = hashlib.sha256(data).hexdigest()
            if digest in {source.sha256 for source in sources}:
                raise ValueError(f"Duplicate source bytes: {name}")
            source_directory = Path(directory) / str(index)
            source_directory.mkdir()
            path = source_directory / PurePosixPath(name).name
            path.write_bytes(data)
            classification_uri = None
            if name.lower().endswith(".zip"):
                included = [normalize_abbyy_for_demo_v2(
                    path, run_id=workflow_run_id, created_at_utc=created,
                    **({"allow_template_routing": True, "allow_duplicate_positions": True}
                       if original_members else {}),
                )]
                supporting = [
                    member.model_dump(mode="json", by_alias=True) for member in original_members
                    if member.role in {"PO_REFERENCE", "TAX_REFERENCE", "SUPPORTING_CSV"}
                ]
                if supporting:
                    included = [package.model_copy(update={"source_references": {
                        **package.source_references,
                        **{
                            f"intake:poReference:{member.name}:row:{index}:poNumber": reference
                            for member in original_members if member.role == "PO_REFERENCE"
                            for index, record in enumerate(member.supporting_records, 1)
                            if (reference := record.get("Order Number")) is not None
                        },
                        "intake:supportingExports": json.dumps({
                            "boundary": "Supporting evidence only, not additional invoices or charge lines. "
                                        "PO Total is not invoice spend; Order Checked is not accounting approval. "
                                        "Multiple PO references remain unresolved; no PO-line identity or allocation is inferred.",
                            "files": supporting,
                        }),
                    }}) for package in included]
                if original_members and not any(member.name.lower().endswith(".pdf") for member in original_members):
                    included = [package.model_copy(update={
                        "normalization_status": NormalizationStatus.REVIEW_REQUIRED,
                        "source_references": {**package.source_references, "intake:pdfStatus": "MISSING_ORIGINAL_PDF"},
                        "data_quality": package.data_quality.model_copy(update={
                            "review_reasons": [*package.data_quality.review_reasons,
                                              "Original PDF is unavailable; recommendations use supplied ABBYY CSV evidence and require source verification."],
                        }),
                    }) for package in included]
            else:
                classified = normalize_jc_workbook(
                    path, run_id=workflow_run_id, created_at_utc=created,
                )
                included = classified.packages
                excluded_count += len(classified.excluded_records)
                classification_uri = _join(run_uri, "ledgers", f"{index:02d}.json")
                artifacts.append((classification_uri, classified.model_dump(mode="json", by_alias=True)))
            if regional_inputs:
                origin = original_members[0].uri if original_members else uri
                region = next(
                    (part for part in (unquote(urlparse(origin).path).split("/") if origin.startswith("https://")
                     else Path(origin).parts) if part in REGIONAL_FOLDERS), "",
                )
                allowed = {"europe"} if region == "eur" else {
                    "us", "usa", "united states", "north america", "ca", "can", "canada",
                }
                if any(package.country_region.strip().casefold() not in allowed for package in included):
                    raise ValueError(f"Invoice country/region does not match its regional input folder: {uri}")
                included = [
                    package.model_copy(update={"source_references": {
                        **package.source_references, "intake:region": region,
                    }}) for package in included
                ]
            existing_ids = {package.package_id for package in packages}
            if any(package.package_id in existing_ids for package in included):
                raise ValueError(f"Duplicate invoice package identity across sources: {uri}")
            packages.extend(included)
            sources.append(IntakeSource(
                file_name=PurePosixPath(name).name, uri=uri, sha256=digest, byte_count=len(data),
                format="ABBYY_ZIP" if name.lower().endswith(".zip") else "JC_WORKBOOK",
                package_ids=[package.package_id for package in included],
                classification_uri=classification_uri,
                original_members=original_members,
            ))
    packages, reconciled_count = _reconcile_ledger_invoices(packages, sources, artifacts)
    excluded_count += reconciled_count
    references = []
    for index, package in enumerate(packages, start=1):
        uri = _join(run_uri, "packages", f"{index:03d}.json")
        artifacts.append((uri, package.model_dump(mode="json", by_alias=True)))
        references.append(InvoicePackageReference(
            package_id=package.package_id, run_id=package.run_id, package_uri=uri,
            expected_invoice_id=package.invoice_id, expected_source_sha256=package.source.sha256,
        ))
    request = DemoWorkflowRequest(
        workflow_run_id=workflow_run_id, requested_at_utc=created, packages=references,
        model_deployment=model_deployment, task_prompt_version="capex-demo-v2-task-suggestion-v1",
        capitalization_policy_version=policy_version, bundling_policy_version=policy_version,
        persist_results=False, allow_synthetic_inputs=False, fail_on_review=False,
    )
    request_uri = _join(run_uri, "request.json")
    manifest = IntakeManifest(
        workflow_run_id=workflow_run_id, created_at_utc=created, sources=sources,
        request_uri=request_uri, package_count=len(packages),
        line_count=sum(len(package.lines) for package in packages),
        excluded_record_count=excluded_count,
        review_required_package_count=sum(
            package.normalization_status == NormalizationStatus.REVIEW_REQUIRED for package in packages
        ),
    )
    artifacts.append((request_uri, request.model_dump(mode="json", by_alias=True)))
    for uri, document in artifacts:
        write(uri, document)
    write(_join(run_uri, "intake.json"), manifest.model_dump(mode="json", by_alias=True))
    return manifest


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-base-uri", required=True)
    parser.add_argument("--regional-inputs", action="store_true",
                        help="Discover invoice exports recursively in eur and na, preserving original PDFs/CSV members.")
    parser.add_argument("--output-base-uri", required=True)
    parser.add_argument("--workflow-run-id", required=True)
    parser.add_argument("--policy-version", required=True)
    parser.add_argument("--model-deployment", default="gpt-5.1")
    args = parser.parse_args(argv)
    manifest = prepare_intake(
        input_base_uri=args.input_base_uri, output_base_uri=args.output_base_uri,
        workflow_run_id=args.workflow_run_id, policy_version=args.policy_version,
        model_deployment=args.model_deployment,
        regional_inputs=args.regional_inputs,
    )
    print(manifest.model_dump_json(by_alias=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
