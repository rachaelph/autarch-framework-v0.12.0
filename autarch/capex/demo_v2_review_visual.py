"""Render immutable, unapproved fixed-asset review snapshots as offline HTML."""
from __future__ import annotations

import argparse
import hashlib
import json
from decimal import Decimal
from pathlib import Path
from typing import Callable, Literal, Mapping, Optional, Sequence
from urllib.parse import urlparse

from pydantic import BaseModel, Field

from .demo_v2_contracts import DemoWorkflowRequest, DemoWorkflowResult
from .demo_v2_intake import IntakeManifest, _validate_base, read_source
from .demo_v2_normalization import NormalizedInvoicePackage


CATEGORIES = {
    "CAPEX": "CAPEX",
    "NUVOLO_RM": "Nuvolo R&M",
    "OPEX_BELOW_THRESHOLD": "OPEX below threshold",
    "OPEX_BY_NATURE": "OPEX by nature",
    "CAPEX_POTENTIAL_BUNDLING": "CAPEX potential bundling",
    "CAPEX_MISSING_SITE": "CAPEX: site information missing",
    "ARO_TAG": "ARO tag",
}


class _TranslatedPackage(BaseModel):
    package_id: str = Field(alias="packageId")
    package_uri: str = Field(alias="packageUri")


class _TranslationReport(BaseModel):
    workflow_run_id: str = Field(alias="workflowRunId")
    status: Literal["SUCCEEDED"]
    stage: Literal["TRANSLATION"]
    engine: Literal["AZURE_TRANSLATOR_NMT"]
    target_language: Literal["en"] = Field(alias="targetLanguage")
    source_descriptions_preserved: Literal[True] = Field(alias="sourceDescriptionsPreserved")
    line_count: int = Field(alias="lineCount", gt=0)
    packages: list[_TranslatedPackage]


def _without_translation(package: NormalizedInvoicePackage) -> dict:
    return package.model_copy(update={"lines": [
        line.model_copy(update={"translation": None}) for line in package.lines
    ]}).model_dump(mode="json", by_alias=True)


def load_review_snapshot(
    intake_uri: str, *, workflow_result_uri: Optional[str] = None,
    translation_report_uri: Optional[str] = None,
    read: Callable[[str], bytes] = read_source,
) -> dict:
    manifest = IntakeManifest.model_validate_json(read(intake_uri))
    request = DemoWorkflowRequest.model_validate_json(read(manifest.request_uri))
    if request.workflow_run_id != manifest.workflow_run_id:
        raise ValueError("Intake and request workflowRunId do not match.")
    packages = []
    for reference in request.packages:
        package = NormalizedInvoicePackage.model_validate_json(read(reference.package_uri))
        if (package.package_id != reference.package_id
                or package.run_id != reference.run_id
                or package.run_id != manifest.workflow_run_id
                or package.invoice_id != reference.expected_invoice_id
                or package.source.sha256 != reference.expected_source_sha256):
            raise ValueError("Package identity does not match its intake reference.")
        if package.context_overlay is not None:
            raise ValueError("This source visual does not accept synthetic context overlays.")
        packages.append(package)
    sources = {package_id: source for source in manifest.sources for package_id in source.package_ids}
    package_ids = [package.package_id for package in packages]
    if (len(set(package_ids)) != len(package_ids)
            or set(package_ids) != set(sources)
            or len(packages) != manifest.package_count
            or sum(len(package.lines) for package in packages) != manifest.line_count):
        raise ValueError("Intake package or line coverage is inconsistent.")
    if any(package.source.sha256 != sources[package.package_id].sha256
           or package.source.file_name != sources[package.package_id].file_name for package in packages):
        raise ValueError("Package source identity does not match the source manifest.")

    if translation_report_uri is not None:
        report = _TranslationReport.model_validate_json(read(translation_report_uri))
        references = {item.package_id: item.package_uri for item in report.packages}
        if (report.workflow_run_id != manifest.workflow_run_id
                or set(references) != set(package_ids)
                or len(references) != len(report.packages)
                or report.line_count != manifest.line_count):
            raise ValueError("Translation report must cover this exact run and every invoice line.")
        translated_packages = []
        for original in packages:
            translated = NormalizedInvoicePackage.model_validate_json(read(references[original.package_id]))
            if (_without_translation(original) != _without_translation(translated)
                    or any(line.translation is None for line in translated.lines)):
                raise ValueError("Translation must preserve every source fact and cover every line.")
            translated_packages.append(translated)
        packages = translated_packages

    result = (DemoWorkflowResult.model_validate_json(read(workflow_result_uri))
              if workflow_result_uri is not None else None)
    return build_review_snapshot(manifest, packages, result=result)


def build_review_snapshot(
    manifest: IntakeManifest,
    packages: Sequence[NormalizedInvoicePackage],
    *,
    result: Optional[DemoWorkflowResult] = None,
    bundling_status: Literal["NOT_EVALUATED", "DEFERRED", "RECORDED"] = "NOT_EVALUATED",
    bundling_evaluated_package_ids: Sequence[str] = (),
    category_guidance: Optional[Mapping[str, Mapping[str, str]]] = None,
) -> dict:
    """Use effective processed lines, never substitute older intake/extraction facts."""
    sources = {}
    for source in manifest.sources:
        for package_id in source.package_ids:
            if package_id in sources:
                raise ValueError("A package must belong to exactly one intake source.")
            sources[package_id] = source
    package_ids = {package.package_id for package in packages}
    if (len(package_ids) != len(packages) or package_ids != set(sources)
            or len(packages) != manifest.package_count):
        raise ValueError("HTML review requires complete intake package coverage.")
    for package in packages:
        source = sources[package.package_id]
        if (package.run_id != manifest.workflow_run_id
                or package.source.sha256 != source.sha256
                or package.source.file_name != source.file_name
                or package.context_overlay is not None):
            raise ValueError("HTML review package identity/provenance does not match this real-source run.")
    evaluated_ids = set(bundling_evaluated_package_ids)
    if not evaluated_ids <= package_ids or (evaluated_ids and bundling_status != "RECORDED"):
        raise ValueError("Bundling evaluation scope does not match the recorded run.")
    expected = {(package.package_id, package.invoice_id, line.line_id)
                for package in packages for line in package.lines}
    if len(expected) != sum(len(package.lines) for package in packages):
        raise ValueError("HTML review contains duplicate source line identities.")
    if result is not None:
        if (result.workflow_run_id != manifest.workflow_run_id or result.errors
                or result.status.value != "SUCCEEDED"
                or {(item.package_id, item.invoice_id, item.line_id)
                    for item in result.task_determinations} != expected
                or {(item.package_id, item.invoice_id, item.line_id)
                    for item in result.assessments} != expected
                or {(item.package_id, item.invoice_id, item.line_count) for item in result.packages}
                != {(package.package_id, package.invoice_id, len(package.lines)) for package in packages}):
            raise ValueError("Workflow result must be successful and cover this exact run and source lines.")
        if any(item.category_suggestion is not None and item.category_suggestion not in CATEGORIES
               for item in result.assessments):
            raise ValueError("HTML review accepts only the seven slide-1 primary categories.")
        if result.bundle_groups and bundling_status == "DEFERRED":
            raise ValueError("Deferred bundling cannot contain recorded candidate groups.")
        for group in result.bundle_groups:
            if any((member.package_id, member.invoice_id, member.line_id) not in expected
                   for member in group.members):
                raise ValueError("A recorded bundle references an invoice line outside this run.")
    elif evaluated_ids or bundling_status != "NOT_EVALUATED":
        raise ValueError("Bundling status requires a recorded workflow result.")
    tasks = {(item.package_id, item.line_id): item for item in result.task_determinations} if result else {}
    assessments = {(item.package_id, item.line_id): item for item in result.assessments} if result else {}
    groups = result.bundle_groups if result else []
    rows = []
    for package in packages:
        source = sources[package.package_id]
        _validate_base(source.uri)
        source_url = source.uri if urlparse(source.uri).scheme == "https" else Path(source.uri).resolve().as_uri()
        for line in package.lines:
            key = (package.package_id, line.line_id)
            task, assessment = tasks.get(key), assessments.get(key)
            conversion = assessment.currency_conversion if assessment else None
            if conversion is not None and (
                conversion.original_currency != line.currency
                or conversion.original_line_amount != Decimal(str(line.line_amount))
                or conversion.original_unit_cost != (
                    Decimal(str(line.unit_cost)) if line.unit_cost is not None else None
                )
            ):
                raise ValueError("USD conversion evidence must match the effective source line.")
            region = package.country_region.strip().casefold()
            region_label = (
                "Canada" if region in {"ca", "can", "canada"} else
                "US" if region in {"us", "usa", "united states", "north america"} else
                "Europe" if region == "europe" else package.country_region
            )
            group_ids = [
                group.bundle_group_id for group in groups
                if any((member.package_id, member.line_id) == key for member in group.members)
            ]
            rows.append({
                "key": json.dumps([manifest.workflow_run_id, package.package_id, line.line_id]),
                "packageId": package.package_id, "invoiceId": package.invoice_id,
                "invoiceNumber": package.invoice_number, "vendor": package.vendor_name,
                "region": region_label, "sourceCountryRegion": package.country_region,
                "sourceFile": source.file_name,
                "sourceUrl": source_url, "sourceSha256": source.sha256,
                "sourceReferences": package.source_references,
                "originalSourceMembers": [member.model_dump(mode="json", by_alias=True)
                                          for member in source.original_members],
                "poNumber": line.source_purchase_order or package.po_number,
                "poLineNumber": line.source_po_line_number,
                "poDistributionNumber": line.source_po_distribution_number,
                "poDistributionReview": assessment.po_distribution_review.model_dump(mode="json", by_alias=True)
                    if assessment is not None and assessment.po_distribution_review is not None else None,
                "lineId": line.line_id, "lineNumber": line.line_number,
                "description": line.description, "amount": line.line_amount, "currency": line.currency,
                "translation": line.translation.model_dump(mode="json", by_alias=True) if line.translation else None,
                "classification": (task.suggested_task_code or task.suggested_asset_class) if task else None,
                "classificationDescription": task.suggested_asset_class if task else None,
                "classificationType": task.classification_type if task else None,
                "category": assessment.category_suggestion if assessment else None,
                "categoryLabel": CATEGORIES.get(assessment.category_suggestion) if assessment else None,
                "currencyConversion": conversion.model_dump(mode="json", by_alias=True) if conversion else None,
                "bundlingEvaluated": package.package_id in evaluated_ids,
                "bundleGroupIds": group_ids,
                "assessment": assessment.model_dump(mode="json", by_alias=True) if assessment else None,
                "task": task.model_dump(mode="json", by_alias=True) if task else None,
                "potentialTags": [
                    tag.model_dump(mode="json", by_alias=True) for tag in task.potential_tags
                ] if task is not None and task.potential_tags is not None else None,
                "reviewReasons": package.data_quality.review_reasons,
            })
    payload = {
        "schemaVersion": "2.0-capex-offline-review", "workflowRunId": manifest.workflow_run_id,
        "mode": "RECORDED_WORKFLOW" if result else "SOURCE_PREVIEW",
        "businessApproved": False, "sqlWrites": 0, "popaWrites": 0,
        "categories": [{"code": code, "label": label} for code, label in CATEGORIES.items()],
        "categoryGuidance": dict(category_guidance or {}),
        "bundling": {
            "status": bundling_status, "evaluatedPackageIds": sorted(evaluated_ids),
            "groups": [group.model_dump(mode="json", by_alias=True) for group in groups],
        },
        "excludedRecordCount": manifest.excluded_record_count,
        "intake": manifest.model_dump(mode="json", by_alias=True), "rows": rows,
        "recordedWorkflow": result.model_dump(mode="json", by_alias=True) if result else None,
    }
    payload["snapshotSha256"] = hashlib.sha256(json.dumps(
        payload, sort_keys=True, ensure_ascii=True, separators=(",", ":"),
    ).encode("ascii")).hexdigest()
    return payload


def render_review_visual(snapshot: dict) -> str:
    payload = json.dumps(snapshot, ensure_ascii=True, allow_nan=False).replace("<", "\\u003c").replace("&", "\\u0026")
    template = Path(__file__).with_name("review-visual.html").read_text(encoding="utf-8")
    return template.replace("/*REVIEW_SNAPSHOT*/", payload, 1)


def write_review_html(uri: str, html: str) -> None:
    """Create one immutable HTML artifact using the worker's existing identity."""
    _validate_base(uri)
    if uri.startswith("https://"):
        from azure.storage.blob import BlobClient, ContentSettings
        from .demo_v2_job import _credential

        with BlobClient.from_blob_url(uri, credential=_credential()) as blob:
            blob.upload_blob(
                html.encode("utf-8"), overwrite=False,
                content_settings=ContentSettings(
                    content_type="text/html; charset=utf-8",
                    content_disposition='attachment; filename="review.html"',
                ),
            )
        return
    output = Path(uri)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as stream:
        stream.write(html)


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--intake", required=True)
    parser.add_argument("--workflow-result")
    parser.add_argument("--translation-report")
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    snapshot = load_review_snapshot(
        args.intake, workflow_result_uri=args.workflow_result,
        translation_report_uri=args.translation_report,
    )
    write_review_html(args.output, render_review_visual(snapshot))
    print(json.dumps({"output": args.output, "mode": snapshot["mode"],
                      "lineCount": len(snapshot["rows"]), "sqlWrites": 0, "popaWrites": 0}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
