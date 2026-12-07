from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from datetime import date
from decimal import Decimal

import pytest

from autarch.capex import demo_v2_adf_sql as sql
from autarch.capex import demo_v2_review_visual as visual
from autarch.capex.demo_v2_contracts import (
    BudgetCurrencyConversion, BundleCandidateGroup, DemoWorkflowResult, PotentialReviewTag,
)
from autarch.capex.demo_v2_intake import IntakeManifest
from autarch.capex.demo_v2_normalization import NormalizedInvoicePackage
from tests.test_capex_demo_v2_adf_job import ReviewModel, run


HTML_BASE = "https://cictaicusst.blob.core.windows.net/landing/capex/output/html"


def snapshot_from_html(html):
    return json.loads(re.search(r'<script id="review-data" type="application/json">(.*?)</script>', html, re.S)[1])


@pytest.fixture
def completed():
    written, html = {}, {}
    summary = run(
        ReviewModel(), written, html_output_base_uri=HTML_BASE,
        write_html=lambda uri, text: html.update({uri: text}),
    )
    manifest = IntakeManifest.model_validate(written[summary["intakeUri"]])
    request = written[summary["requestUri"]]
    packages = [
        NormalizedInvoicePackage.model_validate(written[item["packageUri"]]) for item in request["packages"]
    ]
    result = DemoWorkflowResult.model_validate(written[summary["resultUri"]])
    return summary, written, html, manifest, packages, result


def test_html_has_exactly_seven_primary_categories_and_no_legacy_fallback(completed):
    summary, written, html, _, _, _ = completed
    uri = summary["htmlReviewUri"]
    assert uri == HTML_BASE + "/adf-worker-test/review.html"
    assert summary["htmlReviewSha256"] == hashlib.sha256(html[uri].encode("utf-8")).hexdigest()
    snapshot = snapshot_from_html(html[uri])
    assert summary["htmlSnapshotSha256"] == snapshot["snapshotSha256"]
    assert len(snapshot["categories"]) == 7
    assert [item["label"] for item in snapshot["categories"]] == [
        "CAPEX", "Nuvolo R&M", "OPEX below threshold", "OPEX by nature",
        "CAPEX potential bundling", "CAPEX: site information missing", "ARO tag",
    ]
    assert all(row["category"] is None for row in snapshot["rows"])
    assert len(snapshot["rows"]) == summary["lineCount"] == 30
    assert {row["region"] for row in snapshot["rows"]} == {"US", "Europe"}
    assert all(row["assessment"]["rationale"] for row in snapshot["rows"])
    assert list(written)[-1].endswith("/batch.json")


def test_snapshot_preserves_effective_lines_conversion_and_primary_category(completed):
    _, _, _, manifest, packages, result = completed
    first = packages[0]
    line = first.lines[0]
    changed = line.model_copy(update={"description": "MOCK TEST ONLY: processed line", "line_amount": 2000})
    packages = [first.model_copy(update={"lines": [changed, *first.lines[1:]]}), *packages[1:]]
    conversion = BudgetCurrencyConversion(
        original_currency=line.currency, original_line_amount=Decimal("2000"),
        original_unit_cost=Decimal(str(line.unit_cost)) if line.unit_cost is not None else None,
        line_amount_usd=Decimal("2000"), unit_cost_usd=Decimal(str(line.unit_cost)) if line.unit_cost is not None else None,
        rate_to_usd=Decimal("1"), conversion_status="CONVERTED", policy_as_of_date=date(2026, 11, 20),
    )
    result = result.model_copy(update={"assessments": [
        assessment.model_copy(update={"category_suggestion": "NUVOLO_RM", "currency_conversion": conversion})
        if (assessment.package_id, assessment.line_id) == (first.package_id, line.line_id) else assessment
        for assessment in result.assessments
    ]})
    snapshot = visual.build_review_snapshot(manifest, packages, result=result, bundling_status="DEFERRED")
    row = snapshot["rows"][0]
    assert row["description"] == changed.description
    assert row["amount"] == 2000
    assert row["category"] == "NUVOLO_RM" and row["categoryLabel"] == "Nuvolo R&M"
    assert row["currencyConversion"]["lineAmountUsd"] == "2000"
    assert snapshot["bundling"]["status"] == "DEFERRED"
    assert not any(row["bundlingEvaluated"] for row in snapshot["rows"])
    stale = first.model_copy(update={"lines": [line, *first.lines[1:]]})
    with pytest.raises(ValueError, match="conversion evidence"):
        visual.build_review_snapshot(manifest, [stale, *packages[1:]], result=result)


def test_worker_html_uses_fresh_extraction_and_translation_instead_of_intake_lines(monkeypatch):
    from autarch.capex.demo_v2_normalization import LineDescriptionTranslation
    from tests.test_capex_demo_v2_adf_integration import use_mock_render
    from tests.test_capex_demo_v2_mvp import FixtureModel

    use_mock_render(monkeypatch)

    class Translator:
        def translate(self, descriptions):
            return [LineDescriptionTranslation(
                source_language="fr", language_detection_score=0.99,
                english_text="MOCK TEST ENGLISH: " + description,
            ) for description in descriptions]

    written, html = {}, {}
    summary = run(
        FixtureModel(), written, fresh_pdf_extraction=True, translator=Translator(),
        html_output_base_uri=HTML_BASE, write_html=lambda uri, text: html.update({uri: text}),
    )
    snapshot = snapshot_from_html(html[summary["htmlReviewUri"]])
    assert len(snapshot["rows"]) == summary["lineCount"] == 10
    assert summary["preprocessedLineCount"] == 30
    assert all(row["translation"]["englishText"] == "MOCK TEST ENGLISH: " + row["description"]
               for row in snapshot["rows"])
    result = DemoWorkflowResult.model_validate(written[summary["resultUri"]])
    assert {(row["packageId"], row["lineId"]) for row in snapshot["rows"]} == {
        (item.package_id, item.line_id) for item in result.assessments
    }


@pytest.mark.parametrize("fault", ["wrong-run", "partial-lines", "unknown-category", "source-drift"])
def test_snapshot_rejects_mismatched_results_instead_of_showing_success(completed, fault):
    _, _, _, manifest, packages, result = completed
    if fault == "wrong-run":
        result = result.model_copy(update={"workflow_run_id": "unrelated-run"})
    elif fault == "partial-lines":
        result = result.model_copy(update={"assessments": result.assessments[:-1]})
    elif fault == "unknown-category":
        result = result.model_copy(update={"assessments": [
            result.assessments[0].model_copy(update={"category_suggestion": "REVIEW"}),
            *result.assessments[1:],
        ]})
    else:
        packages = [packages[0].model_copy(update={
            "source": packages[0].source.model_copy(update={"sha256": "f" * 64}),
        }), *packages[1:]]
    with pytest.raises(ValueError):
        visual.build_review_snapshot(manifest, packages, result=result)


def recorded_bundle(manifest, packages, result):
    package = packages[0]
    lines = package.lines[:2]
    return BundleCandidateGroup(
        workflow_run_id=manifest.workflow_run_id, bundle_group_id="MOCK-TEST-ONLY-BUNDLE",
        suggested_task_code="MOCK-TEST-TASK", site_id="MOCK-TEST-SITE", project_id="MOCK-TEST-PROJECT",
        currency=package.currency, total_amount=sum(line.line_amount for line in lines), disposition="CANDIDATE",
        members=[{
            "packageId": package.package_id, "invoiceId": package.invoice_id, "lineId": line.line_id,
            "quantity": line.quantity or 1, "unitCost": line.unit_cost or 0, "lineAmount": line.line_amount,
        } for line in lines],
        rationale="MOCK TEST ONLY: recorded membership for UI verification, not a financial conclusion.",
        created_at_utc=result.completed_at_utc,
    )


def test_recorded_bundles_preserve_membership_and_do_not_imply_other_lines_were_evaluated(completed):
    _, _, _, manifest, packages, result = completed
    group = recorded_bundle(manifest, packages, result)
    result = result.model_copy(update={"bundle_groups": [group]})
    snapshot = visual.build_review_snapshot(
        manifest, packages, result=result, bundling_status="RECORDED",
        bundling_evaluated_package_ids=[packages[0].package_id],
    )
    assert snapshot["bundling"]["groups"][0]["members"] == group.model_dump(mode="json", by_alias=True)["members"]
    assert snapshot["rows"][0]["bundleGroupIds"] == [group.bundle_group_id]
    assert not snapshot["rows"][-1]["bundlingEvaluated"]
    with pytest.raises(ValueError, match="Deferred bundling"):
        visual.build_review_snapshot(manifest, packages, result=result, bundling_status="DEFERRED")
    invalid = group.model_copy(update={"members": [
        group.members[0].model_copy(update={"line_id": "outside-this-run"}), group.members[1],
    ]})
    with pytest.raises(ValueError, match="outside this run"):
        visual.build_review_snapshot(manifest, packages, result=result.model_copy(update={"bundle_groups": [invalid]}))


def test_html_shows_keyword_signals_without_creating_categories_or_bundles(completed):
    _, _, _, manifest, packages, result = completed
    first = result.task_determinations[0]
    line = packages[0].lines[0]
    tags = [PotentialReviewTag(
        tag=tag, reason="MOCK TEST ONLY: contextual screening, not an accounting conclusion.",
        evidence=[{"lineId": line.line_id, "quote": line.description}],
        reference_ids=[reference],
    ) for tag, reference in (
        ("POTENTIAL_BUNDLING", "pptx:capex-poc-v3-nov11:slide-2:1"),
        ("POTENTIAL_REPAIR_MAINTENANCE_OPEX", "sql:ref.RepairMaintenanceIndicator:1"),
        ("POTENTIAL_ARO", "sql:ref.AROIndicator:1"),
    )]
    result = result.model_copy(update={"task_determinations": [
        first.model_copy(update={"potential_tags": tags}), *result.task_determinations[1:],
    ]})
    snapshot = visual.build_review_snapshot(manifest, packages, result=result, bundling_status="DEFERRED")
    rendered = visual.render_review_visual(snapshot)
    assert snapshot_from_html(rendered)["rows"][0]["potentialTags"] == [
        tag.model_dump(mode="json", by_alias=True) for tag in tags
    ]
    assert snapshot["rows"][0]["category"] is None
    assert snapshot["bundling"]["groups"] == []
    assert snapshot["bundling"]["status"] == "DEFERRED"
    assert len(snapshot["categories"]) == 7


@pytest.mark.parametrize("failure", [None, "SQL", "HTML"])
def test_worker_publishes_only_after_sql_and_never_completes_after_html_failure(monkeypatch, failure):
    monkeypatch.setattr(sql, "load_adf_task_master", lambda connection, expected: expected)
    monkeypatch.setattr(sql, "load_adf_asset_class_master", lambda connection, expected: expected)
    events, written = [], {}

    def persist(connection, **kwargs):
        events.append("SQL")
        if failure == "SQL":
            raise OSError("MOCK TEST ONLY SQL failure")
        return {"assessments": len(kwargs["result"].assessments)}

    def write(uri, document):
        events.append("BATCH" if uri.endswith("/batch.json") else uri)
        written[uri] = document

    def html(uri, text):
        assert "SQL" in events
        assert "BATCH" not in events
        events.append("HTML")
        if failure == "HTML":
            raise OSError("MOCK TEST ONLY HTML failure")
        assert len(snapshot_from_html(text)["rows"]) == 30

    monkeypatch.setattr(sql, "persist_adf_results", persist)
    if failure:
        with pytest.raises(OSError, match=f"{failure} failure"):
            run(ReviewModel(), written, connection=object(), html_output_base_uri=HTML_BASE, write=write, write_html=html)
        assert "BATCH" not in events
        if failure == "SQL":
            assert "HTML" not in events
        else:
            marker = next(value for uri, value in written.items() if uri.endswith("/html-failure.json"))
            assert marker["sqlPersistenceAlreadyCommitted"] is True
            assert marker["completionPublished"] is False
    else:
        summary = run(
            ReviewModel(), written, connection=object(), html_output_base_uri=HTML_BASE, write=write, write_html=html,
        )
        assert summary["htmlReviewUri"].endswith("/review.html")
        assert events.index("SQL") < events.index("HTML") < events.index("BATCH")


def test_html_upload_uses_managed_identity_content_type_and_no_overwrite(monkeypatch):
    from autarch.capex import demo_v2_job

    calls = {}

    class Blob:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def upload_blob(self, payload, **kwargs):
            calls.update(payload=payload, **kwargs)

    def from_url(uri, **kwargs):
        calls.update(uri=uri, **kwargs)
        return Blob()

    monkeypatch.setattr(demo_v2_job, "_credential", lambda: "mock-existing-identity")
    monkeypatch.setattr("azure.storage.blob.BlobClient.from_blob_url", from_url)
    visual.write_review_html(HTML_BASE + "/run/review.html", "<html>test</html>")
    assert calls["credential"] == "mock-existing-identity"
    assert calls["payload"] == b"<html>test</html>" and calls["overwrite"] is False
    assert calls["content_settings"].content_type == "text/html; charset=utf-8"
    assert calls["content_settings"].content_disposition.startswith("attachment")


def test_html_is_script_safe_local_output_is_exclusive_and_javascript_parses(completed, tmp_path):
    summary, _, html, _, _, _ = completed
    snapshot = snapshot_from_html(html[summary["htmlReviewUri"]])
    snapshot["rows"][0]["description"] = '</script><img src=x onerror="alert(1)">'
    rendered = visual.render_review_visual(snapshot)
    assert '</script><img' not in rendered
    assert snapshot_from_html(rendered)["rows"][0]["description"] == snapshot["rows"][0]["description"]
    destination = tmp_path / "nested" / "review.html"
    visual.write_review_html(str(destination), rendered)
    with pytest.raises(FileExistsError):
        visual.write_review_html(str(destination), "must not overwrite")
    assert destination.read_text(encoding="utf-8") == rendered
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node is unavailable for JavaScript syntax verification")
    script = re.findall(r"<script>(.*?)</script>", rendered, re.S)[0]
    checked = subprocess.run([node, "--check"], input=script, text=True, capture_output=True, timeout=30)
    assert checked.returncode == 0, checked.stderr
