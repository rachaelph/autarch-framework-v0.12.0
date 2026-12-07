from __future__ import annotations

import hashlib
import io
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlparse

import pytest

from autarch.capex import demo_v2_intake as intake
from autarch.capex.demo_v2_contracts import DemoWorkflowRequest
from autarch.capex.demo_v2_job import _package_from_payload
from autarch.capex.demo_v2_normalization import JCWorkbookNormalizationResult
from tests.test_abbyy_adapter import HEADER_FIELDS, LINE_FIELDS, csv_bytes, valid_header, valid_lines


DATA = Path(__file__).resolve().parents[1] / "examples" / "data" / "capex"
CREATED = datetime(2026, 11, 10, tzinfo=timezone.utc)
INPUT = "https://cictaicusst.blob.core.windows.net/landing/capex/input"
OUTPUT = "https://cictaicusst.blob.core.windows.net/processed/capex/thursday"


def read_fixture(uri: str) -> bytes:
    return (DATA / unquote(urlparse(uri).path.rsplit("/", 1)[-1])).read_bytes()


def prepare(**overrides):
    written = {}

    def write(uri, value):
        if uri in written:
            raise FileExistsError(uri)
        written[uri] = value

    args = dict(
        input_base_uri=INPUT, output_base_uri=OUTPUT, workflow_run_id="adf-intake-test",
        policy_version="test-unapproved-policy", created_at_utc=CREATED,
        read=read_fixture, write=write,
    )
    args.update(overrides)
    result = intake.prepare_intake(**args)
    return result, written


def loose_export(base, *, country, header_name, invoice_id):
    base.mkdir(parents=True)
    header = {**valid_header(), "Business Unit/Country": country, "Transaction id": invoice_id}
    (base / header_name).write_bytes(csv_bytes(HEADER_FIELDS, [header]))
    (base / "Line Items_1.csv").write_bytes(csv_bytes(LINE_FIELDS, valid_lines()))
    (base / "original.pdf").write_bytes(b"%PDF-TEST-ONLY")
    (base / "Taxes_1.csv").write_bytes(b"Tax\n")


def test_nested_loose_exports_preserve_every_original_member_and_route_source_classes_with_review(tmp_path):
    source = tmp_path / "input"
    loose_export(source / "na" / "canadian invoice", country="",
                 header_name="Non-Trade Invoices - CA_CTI01.csv", invoice_id="CA-TEST")
    loose_export(source / "eur", country="DK",
                 header_name="Invoice Processing Team - Non-Trade Invoices - EU.csv", invoice_id="EU-TEST")
    manifest = intake.prepare_intake(
        input_base_uri=str(source), output_base_uri=str(tmp_path / "output"),
        workflow_run_id="loose-test", policy_version="test", regional_inputs=True,
    )
    assert manifest.package_count == 2 and len(manifest.sources) == 2
    assert sum(len(item.original_members) for item in manifest.sources) == 8
    for item in manifest.sources:
        with zipfile.ZipFile(item.uri) as archive:
            for member in item.original_members:
                original = Path(member.uri).read_bytes()
                assert archive.read(member.name) == original
                assert member.sha256 == hashlib.sha256(original).hexdigest()
    request = DemoWorkflowRequest.model_validate_json(Path(manifest.request_uri).read_text())
    packages = [json.loads(Path(ref.package_uri).read_text()) for ref in request.packages]
    ca = next(package for package in packages if package["invoiceId"] == "CA-TEST")
    assert ca["countryRegion"] == "CA"
    assert ca["sourceReferences"]["Source System"] == "CTI"
    assert ca["sourceReferences"]["Original Country"] == ""
    assert any("Verify country" in reason for reason in ca["dataQuality"]["reviewReasons"])
    assert next(p for p in packages if p["invoiceId"] == "EU-TEST")["countryRegion"] == "Europe"


@pytest.mark.parametrize(("second_po", "expected_order"), [
    ("PO-B", "7260914"), ("FWKD9999999", None), ("FWKD12X", None),
])
def test_csv_only_invoice_retains_all_lines_and_pdf_missing_review_without_fake_vision_calls(
    tmp_path, monkeypatch, second_po, expected_order,
):
    from autarch.capex.demo_v2_adf_extraction import extract_adf_pdfs
    from tests.test_capex_demo_v2_adf_job import ReviewModel

    source = tmp_path / "input"
    loose_export(source / "na", country="", header_name="Non-Trade Invoices - CA_MACS.csv", invoice_id="CA-CSV")
    (source / "na" / "original.pdf").unlink()
    rows = valid_lines()
    rows[1]["Position"] = rows[0]["Position"]
    (source / "na" / "Line Items_1.csv").write_bytes(csv_bytes(LINE_FIELDS, rows))
    (source / "na" / "Non-Trade Invoices - CA_MACS.json").write_text('{"export":"original evidence"}')
    (source / "na" / "Line Items_test.json").write_text('{"export":"original line evidence"}')
    (source / "na" / "Pages").mkdir()
    (source / "na" / "Pages" / "page_1.jpg").write_bytes(b"original exported page image")
    (source / "na" / "Purchase Order_1.csv").write_bytes(
        f"Order Checked,Order Number,Total\nFalse,FWKD7260914,5000.00\nTrue,{second_po},10000.00\n".encode()
    )
    (source / "eur").mkdir()
    manifest = intake.prepare_intake(
        input_base_uri=str(source), output_base_uri=str(tmp_path / "output"),
        workflow_run_id="csv-only-test", policy_version="test", regional_inputs=True,
    )
    request = DemoWorkflowRequest.model_validate_json(Path(manifest.request_uri).read_text())
    reference = request.packages[0]
    assert {member.name for member in manifest.sources[0].original_members} >= {
        "Non-Trade Invoices - CA_MACS.json", "Line Items_test.json", "Pages/page_1.jpg",
    }
    member_by_name = {member.name: member for member in manifest.sources[0].original_members}
    po = member_by_name["Purchase Order_1.csv"]
    assert po.role == "PO_REFERENCE" and po.table_row_count == 2
    assert [row["Order Number"] for row in po.supporting_records] == ["FWKD7260914", second_po]
    assert member_by_name["Pages/page_1.jpg"].role == "PAGE_IMAGE"
    assert member_by_name["Line Items_1.csv"].role == "CHARGE_LINE_EXPORT"
    assert member_by_name["Line Items_test.json"].role == "OCR_JSON"
    package = _package_from_payload(json.loads(Path(reference.package_uri).read_text()),
                                    package_id=reference.package_id)
    assert package.source_references["intake:pdfStatus"] == "MISSING_ORIGINAL_PDF"
    assert package.source_references["Source System"] == "MACS"
    support = json.loads(package.source_references["intake:supportingExports"])
    assert "PO Total is not invoice spend" in support["boundary"]
    assert package.po_number not in {"FWKD7260914", second_po}
    assert package.nuvolo_context.risk_flag
    assert package.nuvolo_context.work_order_no == expected_order
    assert bool(package.nuvolo_context.review_reasons) is (expected_order is None)
    assert package.invoice_total not in {5000, 10000, 15000}
    assert any("Original PDF is unavailable" in reason for reason in package.data_quality.review_reasons)
    assert len({line.line_id for line in package.lines}) == 2
    assert [package.source_references[f"line:{line.line_id}:Original Position"]
            for line in package.lines] == ["1", "1"]
    assert any("Duplicate original Position" in reason for reason in package.data_quality.review_reasons)
    provider = ReviewModel()
    monkeypatch.setattr(provider, "supports_vision", lambda: True)
    result = extract_adf_pdfs(
        packages=[package], intake=manifest, provider=provider, run_uri="memory://test",
        read=lambda uri: Path(uri).read_bytes(),
        write=lambda uri, value: pytest.fail("No fabricated PDF-extraction artifact"),
    )
    assert result.packages == [package] and not result.calls and not result.documents
    assert len(result.packages[0].lines) == 2


@pytest.mark.parametrize("difference", [None, "vendor", "currency", "country_region", "invoice_total", "no_pdf"])
def test_matched_ledger_is_supporting_evidence_not_an_extra_invoice_or_charge(difference):
    from tests.test_capex_demo_v2_task_suggestion import _line, _package

    line = _line("line-1", "MOCK TEST ONLY: equipment").model_copy(update={
        "currency": "EUR", "line_amount": 2157, "unit_cost": None, "quantity": None,
    })
    invoice = _package([line]).model_copy(update={
        "invoice_number": "20294", "vendor_name": "Gilbarco GmbH", "currency": "EUR",
        "country_region": "Europe", "invoice_total": 2157,
    })
    ledger = invoice.model_copy(update={
        "package_id": "ledger-package", "invoice_id": "JC:20294", "vendor_name": "GILBARCO GMBH",
        "source": invoice.source.model_copy(update={"source_system": "JDE_PROJECT_ACCOUNTING"}),
    })
    if difference not in {None, "no_pdf"}:
        field = "vendor_name" if difference == "vendor" else difference
        value = {"vendor": "OTHER VENDOR", "currency": "GBP", "country_region": "CA", "invoice_total": 2158}[difference]
        ledger = ledger.model_copy(update={field: value})
        if difference in {"currency", "invoice_total"}:
            ledger = ledger.model_copy(update={"lines": [
                item.model_copy(update={"currency" if difference == "currency" else "line_amount": value})
                for item in ledger.lines
            ]})
    sources = [
        intake.IntakeSource(
            file_name="MOCK.zip", uri="memory://invoice", sha256=invoice.source.sha256,
            byte_count=10, format="ABBYY_ZIP", package_ids=[invoice.package_id],
            original_members=[] if difference == "no_pdf" else [intake.IntakeSourceMember(
                name="MOCK.pdf", uri="memory://pdf", sha256="a" * 64, byte_count=10, role="PDF_EVIDENCE",
            )],
        ),
        intake.IntakeSource(
            file_name="MOCK.xlsx", uri="memory://workbook", sha256=ledger.source.sha256,
            byte_count=10, format="JC_WORKBOOK", package_ids=[ledger.package_id],
            classification_uri="memory://ledger.json",
        ),
    ]
    document = {"packages": [ledger.model_dump(mode="json", by_alias=True)], "excludedRecords": []}
    actual, removed = intake._reconcile_ledger_invoices(
        [ledger, invoice], sources, [("memory://ledger.json", document)],
    )
    if difference is not None:
        assert actual == [ledger, invoice] and removed == 0
        return
    assert removed == 1 and len(actual) == 1
    assert actual[0].invoice_total == invoice.invoice_total
    assert actual[0].lines == invoice.lines and actual[0].po_number == invoice.po_number
    assert sources[1].package_ids == [] and document["packages"] == []
    assert len(document["excludedRecords"]) == 1
    assert json.loads(actual[0].source_references["intake:supportingLedgerInvoices"]) == [
        ledger.model_dump(mode="json", by_alias=True),
    ]


@pytest.mark.parametrize("problem", ["extra-pdf", "missing-lines", "unrelated-file"])
def test_loose_sources_fail_explicitly_instead_of_skipping_invoices_or_attaching_ambiguous_files(tmp_path, problem):
    source = tmp_path / "input"
    loose_export(source / "na", country="US", header_name="Non-Trade Invoices - US.csv", invoice_id="US-TEST")
    (source / "eur").mkdir()
    if problem == "extra-pdf":
        (source / "na" / "second.pdf").write_bytes(b"%PDF-OTHER")
    elif problem == "missing-lines":
        (source / "na" / "Line Items_1.csv").unlink()
    else:
        (source / "na" / "unrelated.txt").write_text("unsupported")
    with pytest.raises(ValueError):
        intake.prepare_intake(
            input_base_uri=str(source), output_base_uri=str(tmp_path / "output"),
            workflow_run_id="loose-test", policy_version="test", regional_inputs=True,
        )


def test_all_four_original_sources_produce_ten_packages_thirty_lines_and_seven_exclusions():
    manifest, written = prepare()
    assert manifest.package_count == 10
    assert manifest.line_count == 30
    assert manifest.excluded_record_count == 7
    assert manifest.review_required_package_count == 10
    assert manifest.model_calls == manifest.sql_writes == 0
    assert manifest.business_approved is False
    assert [source.file_name for source in manifest.sources] == list(intake.SOURCE_FILES)
    assert all(
        source.sha256 == hashlib.sha256((DATA / source.file_name).read_bytes()).hexdigest()
        for source in manifest.sources
    )
    request = DemoWorkflowRequest.model_validate(written[manifest.request_uri])
    assert not request.persist_results
    assert not request.allow_synthetic_inputs
    assert request.workflow_run_id == manifest.workflow_run_id
    assert request.capitalization_policy_version == "test-unapproved-policy"
    packages = [
        _package_from_payload(written[ref.package_uri], package_id=ref.package_id)
        for ref in request.packages
    ]
    assert len({package.package_id for package in packages}) == 10
    assert all(package.run_id == request.workflow_run_id for package in packages)
    assert all(package.context_overlay is None for package in packages)
    assert all(
        ref.expected_source_sha256 == package.source.sha256
        and ref.expected_invoice_id == package.invoice_id
        for ref, package in zip(request.packages, packages)
    )
    assert {line.currency for package in packages for line in package.lines} == {"USD", "EUR", "DKK"}
    assert all(
        line.source_transaction_type in (None, "AI")
        for package in packages for line in package.lines
    )
    for source in manifest.sources:
        if source.classification_uri:
            ledger = JCWorkbookNormalizationResult.model_validate(written[source.classification_uri])
            assert {row.transaction_type for row in ledger.excluded_records} <= {"JP", "OV"}
    assert list(written)[-1] == f"{OUTPUT}/adf-intake-test/intake.json"


def test_missing_source_stops_before_publishing_any_artifacts():
    written = []

    def read(uri):
        if "JC2000A07814" in uri:
            raise FileNotFoundError(uri)
        return read_fixture(uri)

    with pytest.raises(FileNotFoundError):
        prepare(read=read, write=lambda uri, value: written.append(uri))
    assert written == []


def test_regional_intake_discovers_new_names_and_preserves_same_named_sources(tmp_path, monkeypatch):
    for region in intake.REGIONAL_FOLDERS:
        (tmp_path / region).mkdir()
    original_normalize = intake.normalize_abbyy_for_demo_v2
    european_digest = hashlib.sha256((DATA / intake.SOURCE_FILES[0]).read_bytes()).hexdigest()

    def normalize(*args, **kwargs):
        package = original_normalize(*args, **kwargs)
        if package.source.sha256 == european_digest:
            return package.model_copy(update={"country_region": "Europe"})
        return package

    monkeypatch.setattr(intake, "normalize_abbyy_for_demo_v2", normalize)
    for region, original in zip(intake.REGIONAL_FOLDERS, intake.SOURCE_FILES[:2]):
        (tmp_path / region / "new invoice.ZIP").write_bytes((DATA / original).read_bytes())
    manifest, written = prepare(
        input_base_uri=str(tmp_path), regional_inputs=True,
        read=lambda uri: Path(uri).read_bytes(),
    )
    assert manifest.package_count == 2
    assert [source.uri for source in manifest.sources] == [
        str(tmp_path / region / "new invoice.ZIP") for region in intake.REGIONAL_FOLDERS
    ]
    assert len({source.sha256 for source in manifest.sources}) == 2
    assert {source.file_name for source in manifest.sources} == {"new invoice.ZIP"}
    assert len(written[manifest.request_uri]["packages"]) == 2


def test_wrong_regional_folder_fails_before_output(tmp_path):
    for region in intake.REGIONAL_FOLDERS:
        (tmp_path / region).mkdir()
    (tmp_path / "eur" / "us-invoice.zip").write_bytes((DATA / intake.SOURCE_FILES[0]).read_bytes())
    written = []
    with pytest.raises(ValueError, match="does not match its regional input folder"):
        prepare(
            input_base_uri=str(tmp_path), regional_inputs=True, read=lambda uri: Path(uri).read_bytes(),
            write=lambda uri, value: written.append(uri),
        )
    assert written == []


@pytest.mark.parametrize("unsupported", [False, True])
def test_empty_or_unsupported_regional_inputs_fail_before_reads_and_outputs(tmp_path, unsupported):
    for region in intake.REGIONAL_FOLDERS:
        (tmp_path / region).mkdir()
    if unsupported:
        (tmp_path / "na" / "invoice.pdf").write_bytes(b"%PDF-")
    written = []
    with pytest.raises(ValueError, match="Unsupported invoice source" if unsupported else "No invoice files"):
        prepare(
            input_base_uri=str(tmp_path), regional_inputs=True,
            read=lambda uri: pytest.fail("Source bytes must not be read"),
            write=lambda uri, value: written.append(uri),
        )
    assert written == []


def test_regional_intake_allows_one_empty_region_but_rejects_duplicate_source_bytes(tmp_path):
    for region in intake.REGIONAL_FOLDERS:
        (tmp_path / region).mkdir()
    data = (DATA / intake.SOURCE_FILES[0]).read_bytes()
    (tmp_path / "na" / "invoice.zip").write_bytes(data)
    manifest, _ = prepare(
        input_base_uri=str(tmp_path), regional_inputs=True, read=lambda uri: Path(uri).read_bytes(),
    )
    assert len(manifest.sources) == manifest.package_count == 1
    (tmp_path / "na" / "copy.zip").write_bytes(data)
    written = []
    with pytest.raises(ValueError, match="Duplicate source bytes"):
        prepare(
            input_base_uri=str(tmp_path), regional_inputs=True, read=lambda uri: Path(uri).read_bytes(),
            write=lambda uri, value: written.append(uri),
        )
    assert written == []


def test_blob_regional_listing_is_prefix_scoped_and_includes_nested_files_not_folder_markers(monkeypatch):
    from types import SimpleNamespace

    calls = {}

    class Container:
        def __init__(self, **kwargs):
            calls.update(kwargs)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def list_blobs(self, **kwargs):
            calls.update(kwargs)
            return [
                SimpleNamespace(name="capex/invoices/na/z.xlsx", size=1),
                SimpleNamespace(name="capex/invoices/na/a file.zip", size=1),
                SimpleNamespace(name="capex/invoices/na/subfolder/included.zip", size=1),
                SimpleNamespace(name="capex/invoices/na/subfolder", size=0),
                SimpleNamespace(name="capex/invoices/na/", size=0),
            ]

    monkeypatch.setattr(intake, "_credential", lambda: "test-credential")
    monkeypatch.setattr("azure.storage.blob.ContainerClient", Container)
    assert intake._list_source_files(
        "https://cictaicusst.blob.core.windows.net/landing/capex/invoices/na"
    ) == ["a file.zip", "subfolder/included.zip", "z.xlsx"]
    assert calls == {
        "account_url": "https://cictaicusst.blob.core.windows.net",
        "container_name": "landing", "credential": "test-credential",
        "name_starts_with": "capex/invoices/na/",
    }


def test_partial_upload_does_not_publish_ready_manifest():
    written = []

    def write(uri, value):
        if len(written) == 2:
            raise OSError("Controlled upload failure")
        written.append(uri)

    with pytest.raises(OSError, match="upload failure"):
        prepare(write=write)
    assert len(written) == 2
    assert not any(uri.endswith("/intake.json") for uri in written)


@pytest.mark.parametrize("run_id", ["../escape", "a/b", "a\\b", "", "a" * 129])
def test_invalid_run_identity_is_rejected_before_io(run_id):
    def read(uri):
        pytest.fail("No source should be accessed")

    with pytest.raises(ValueError, match="workflowRunId"):
        prepare(workflow_run_id=run_id, read=read)


@pytest.mark.parametrize("uri", [
    "http://cictaicusst.blob.core.windows.net/landing",
    "https://cictaicusst.blob.core.windows.net/landing?sig=secret",
    "https://user:password@cictaicusst.blob.core.windows.net/landing",
    "https://unrelated.example/landing",
    "https://cictaicusst.blob.core.windows.net",
])
def test_invalid_source_bases_are_rejected(uri):
    with pytest.raises(ValueError, match="base URI"):
        prepare(input_base_uri=uri)


@pytest.mark.parametrize("member", ["../escape.csv", "/absolute.csv", "C:\\escape.csv"])
def test_unsafe_archive_members_are_rejected(member):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        archive.writestr(member, "test")
    with pytest.raises(ValueError, match="Unsafe"):
        intake._validate_archive(stream.getvalue(), "test.zip")


def test_expanded_archive_limit_and_invalid_archive(monkeypatch):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("test.csv", "x" * 100)
    monkeypatch.setattr(intake, "MAX_ARCHIVE_BYTES", 50)
    with pytest.raises(ValueError, match="uncompressed"):
        intake._validate_archive(stream.getvalue(), "test.zip")
    with pytest.raises(ValueError, match="not a valid"):
        intake._validate_archive(b"not an archive", "test.xlsx")


def test_local_cli_writes_new_run_and_refuses_overwrite(tmp_path, capsys):
    arguments = [
        "--input-base-uri", str(DATA), "--output-base-uri", str(tmp_path),
        "--workflow-run-id", "local-test", "--policy-version", "test-unapproved-policy",
    ]
    assert intake.main(arguments) == 0
    summary = json.loads(capsys.readouterr().out)
    manifest = tmp_path / "local-test" / "intake.json"
    assert summary["stage"] == "INPUTS_PREPARED"
    assert json.loads(manifest.read_text(encoding="utf-8"))["packageCount"] == 10
    original = manifest.read_bytes()
    with pytest.raises(FileExistsError):
        intake.main(arguments)
    assert manifest.read_bytes() == original


def test_blob_download_is_size_checked_and_etag_pinned(monkeypatch):
    from azure.core import MatchConditions
    from azure.storage.blob import BlobClient
    from types import SimpleNamespace

    calls = {}

    class Blob:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def get_blob_properties(self):
            return SimpleNamespace(size=10, etag="pinned-etag")

        def download_blob(self, **kwargs):
            calls.update(kwargs)
            return SimpleNamespace(readall=lambda: b"test-bytes")

    monkeypatch.setattr(intake, "_credential", lambda: object())
    monkeypatch.setattr(BlobClient, "from_blob_url", lambda *args, **kwargs: Blob())
    assert intake.read_source(INPUT + "/test.zip") == b"test-bytes"
    assert calls == {"etag": "pinned-etag", "match_condition": MatchConditions.IfNotModified}
    calls.clear()
    monkeypatch.setattr(intake, "MAX_SOURCE_BYTES", 5)
    with pytest.raises(ValueError, match="Source must be"):
        intake.read_source(INPUT + "/test.zip")
    assert calls == {}
