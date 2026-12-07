from __future__ import annotations

import json

import pytest

from autarch.capex import demo_v2_adf_job as job, demo_v2_adf_sql as sql, demo_v2_intake as intake
from autarch.capex.demo_v2_canada_tasks import CANADIAN_CATALOG_SHEETS, select_canadian_catalog
from autarch.capex.demo_v2_contracts import DemoWorkflowRequest, InvoicePackageReference
from autarch.capex.demo_v2_reference import canonical_sha256
from tests.test_capex_demo_v2_adf_job import run
from tests.test_capex_demo_v2_adf_integration import use_mock_render
from tests.test_capex_demo_v2_sql_policy import GovernedModel, references
from tests.test_capex_demo_v2_task_suggestion import NOW, _line, _package, _snapshot, _task


def canada(references=None, system="ABBYY", po=None):
    return _package([_line("1", "MOCK TEST ONLY: equipment")]).model_copy(update={
        "country_region": "CA", "source_references": references or {}, "po_number": po,
        "source": _package([_line("1", "equipment")]).source.model_copy(update={"source_system": system}),
    })


@pytest.mark.parametrize("facts,system,expected,temporary", [
    ({"AFE Number": "27EC0008"}, "ABBYY", "CTI", False),
    ({"Project Number": " ec0008 "}, "ABBYY", "CTI", False),
    ({"Project_Number": "25CE0083"}, "ABBYY", "MACS", True),
    ({"Project Number": "10045COU26"}, "ABBYY", "MACS", True),
    ({}, "MACS:2", "MACS", False),
    ({}, "CTI:3", "CTI", False),
    ({"Project Number": "25CE0083"}, "CTI:3", "CTI", False),
    ({"Customer PO": "27EC0008"}, "ABBYY", "CTI", False),
    ({"Project Number": "27EC0008"}, "MACS", None, False),
    ({"Project Number": "27EC0008", "AFE Number": "25CE0083"}, "ABBYY", None, False),
    ({"Project Number": "10045EC26"}, "ABBYY", None, False),
    ({"Project Number": "UNKNOWN"}, "ABBYY", None, False),
    ({"Project Number": "DEMO-PROJECT-1"}, "ABBYY", None, False),
    ({"Work Order Number": "FWKD7819574"}, "ABBYY", None, False),
    ({}, "ABBYY", None, False),
])
def test_project_and_authoritative_source_routing_never_guess_unknown_catalog(
    facts, system, expected, temporary,
):
    selection = select_canadian_catalog(canada(facts, system))
    assert selection.selected_catalog == expected
    assert selection.temporary_assumption is temporary
    assert selection.reason and selection.evidence


@pytest.fixture
def catalogs():
    return {
        catalog: _snapshot().model_copy(update={
            "region_code": "CA", "snapshot_id": f"MOCK-{catalog}",
            "source": _snapshot().source.model_copy(update={
                "sheet_name": sheet, "file_name": "MOCK-CANADA.xlsx",
            }),
            "tasks": [_task("0007", f"MOCK {catalog} meaning", "EQUIPMENT", "EQUIPMENT")],
            "active_task_count": 1, "total_source_rows": 1,
        }) for catalog, sheet in CANADIAN_CATALOG_SHEETS.items()
    }


class CandidateModel(GovernedModel):
    def complete(self, prompt, system=None):
        if prompt.startswith("Invoice request JSON:"):
            request = json.JSONDecoder().raw_decode(prompt.split("\n", 1)[1])[0]
            if request.get("taskMasterCatalog") in CANADIAN_CATALOG_SHEETS.values():
                self.requests.append(request)
                rows = []
                for line in request["lines"]:
                    task = line["candidates"][0] if line["candidates"] else None
                    rows.append({
                        "lineId": line["lineId"], "resolutionStatus": "RESOLVED" if task else "REVIEW",
                        "taskCode": task["taskCode"] if task else None, "confidence": 0.8,
                        "rationale": "MOCK TEST ONLY: selected supplied catalog candidate",
                        "unresolvedReason": None if task else "MOCK TEST ONLY: no candidate",
                        "evidenceRefs": [f"line:{line['lineId']}"] + (
                            [f"task:{task['taskCode']}"] if task else []
                        ),
                    })
                return json.dumps({"lines": rows})
        elif json.loads(prompt).get("stage") == "TASK_RETRIEVAL":
            request = json.loads(prompt)
            if request["invoice"]["countryRegion"] == "CA":
                self.requests.append(request)
                return json.dumps({"lines": [
                    {"lineId": line["lineId"], "query": request["categoryNames"][0]}
                    for line in request["invoice"]["lines"]
                ]})
        return super().complete(prompt, system)


@pytest.mark.parametrize("project,catalog", [
    ("27EC0008", "CTI"), ("25CE0083", "MACS"), (None, None), ("conflict", None),
])
def test_same_code_meanings_stay_separate_and_unknown_catalog_has_only_review_candidates(catalogs, project, catalog):
    package = canada(
        {"AFE Number": "27EC0008" if project == "conflict" else project} if project else {},
        system="MACS" if project == "conflict" else "ABBYY",
    )
    workflow = job.AdfDecisionWorkflow(
        sources=[package], provider=CandidateModel(), deployment="MOCK_TEST_ONLY",
        task_master=_snapshot(), fixture_id="MOCK", input_sha256="a" * 64,
    )
    workflow.canadian_catalogs = catalogs
    task, = workflow.resolve(package, DemoWorkflowRequest(
        workflow_run_id="MOCK", requested_at_utc=NOW,
        packages=[InvoicePackageReference(
            package_id=package.package_id, run_id=package.run_id, package_uri="memory://MOCK",
        )],
        model_deployment="MOCK_TEST_ONLY", task_prompt_version="MOCK",
    ))
    assert task.canadian_catalog_selection.selected_catalog == catalog
    if catalog:
        assert task.suggested_task_code == "0007"
        assert task.suggested_asset_class == f"MOCK {catalog} meaning"
        assert task.task_master_sha256 == canonical_sha256(catalogs[catalog].model_dump(mode="json", by_alias=True))
        assert len(workflow.calls) == 1
    else:
        assert task.resolution_status == "REVIEW" and task.suggested_task_code is None
        assert [(c.catalog, c.task_code, c.description) for c in task.canadian_task_candidates] == [
            ("MACS", "0007", "MOCK MACS meaning"), ("CTI", "0007", "MOCK CTI meaning"),
        ]
        assert len(workflow.calls) == 2


class CatalogConnection:
    def __init__(self, rows):
        self.rows = rows
        self.closed = False
        self.rolled_back = False

    def cursor(self):
        return self

    def execute(self, query):
        assert "pub.v1_TaskMaster" in query and "regionCode='CA'" in query

    def fetchall(self):
        return [(json.dumps(self.rows),)]

    def rollback(self):
        self.rolled_back = True

    def close(self):
        self.closed = True


@pytest.mark.parametrize("catalog", ["MACS", "CTI", None])
def test_native_sql_persistence_uses_selected_canadian_sheet_not_batch_us_catalog(catalogs, catalog):
    from autarch.capex.demo_v2_job import _persist_task_determinations
    from tests.test_capex_task_suggestion_persistence import FakeConnection, FakeCursor

    package = canada(system=catalog or "ABBYY")
    request = DemoWorkflowRequest(
        workflow_run_id="MOCK", requested_at_utc=NOW,
        packages=[InvoicePackageReference(
            package_id=package.package_id, run_id=package.run_id, package_uri="memory://MOCK",
        )], model_deployment="MOCK_TEST_ONLY", task_prompt_version="MOCK",
    )
    workflow = job.AdfDecisionWorkflow(
        sources=[package], provider=CandidateModel(), deployment="MOCK_TEST_ONLY",
        task_master=_snapshot(), fixture_id="MOCK", input_sha256="a" * 64,
    )
    workflow.canadian_catalogs = catalogs
    determinations = workflow.resolve(package, request)
    cursor = FakeCursor(allowed_task_codes=("0007",))
    connection = FakeConnection(cursor)
    assert _persist_task_determinations(
        connection=connection, package=package, request=request, determinations=determinations,
    ) == 1
    queries = [(query, parameters) for query, parameters in cursor.executed
               if "FROM [pub].[v1_TaskMaster]" in query]
    if catalog:
        assert len(queries) == 1 and queries[0][1] == ("CA", CANADIAN_CATALOG_SHEETS[catalog])
        assert cursor.inserted[0][8] == "0007"
        assert cursor.inserted[0][18] == canonical_sha256(
            catalogs[catalog].model_dump(mode="json", by_alias=True),
        ).upper()
    else:
        assert not queries and cursor.inserted[0][8] is None


@pytest.mark.parametrize("fault", [None, "missing_catalog", "duplicate", "wrong_sheet", "mixed_source", "inactive"])
def test_sql_loader_reads_separate_current_catalogs_and_rejects_invalid_rows(catalogs, fault):
    rows = [{
        **snapshot.tasks[0].model_dump(mode="json", by_alias=True, exclude={"search_text"}),
        "regionCode": "CA", "sourceFile": snapshot.source.file_name,
        "sourceSheet": snapshot.source.sheet_name, "sourceVersion": snapshot.source.source_version,
        "sourceSha256": snapshot.source.sha256,
    } for snapshot in catalogs.values()]
    if fault == "missing_catalog":
        rows.pop()
    elif fault == "duplicate":
        rows.append(rows[0])
    elif fault == "wrong_sheet":
        rows[0]["sourceSheet"] = "US Task Type"
    elif fault == "mixed_source":
        rows[0]["sourceSha256"] = "B" * 64
    elif fault == "inactive":
        rows[0]["active"] = False
    connection = CatalogConnection(rows)
    if fault:
        with pytest.raises(ValueError):
            sql.load_adf_canadian_task_masters(connection)
    else:
        loaded = sql.load_adf_canadian_task_masters(connection)
        assert set(loaded) == {"MACS", "CTI"}
        assert [loaded[c].tasks[0].description for c in ("MACS", "CTI")] == [
            "MOCK MACS meaning", "MOCK CTI meaning",
        ]
    assert connection.closed and connection.rolled_back


@pytest.mark.parametrize("project,expected,drift", [
    ("27EC0008", "CTI", False), ("25CE0083", "MACS", False), (None, None, False),
    ("27EC0008", "CTI", True),
])
def test_worker_carries_catalog_evidence_and_nuvolo_to_sql_handoff_and_html(
    monkeypatch, references, catalogs, project, expected, drift,
):
    use_mock_render(monkeypatch)
    original = intake.normalize_abbyy_for_demo_v2

    def normalize(path, **kwargs):
        package = original(path, **kwargs)
        if path.name == intake.SOURCE_FILES[0]:
            return package.model_copy(update={
                "country_region": "CA", "source_references": {
                    "Customer PO": "FFX0001234", **({"AFE Number": project} if project else {}),
                },
            })
        return package

    monkeypatch.setattr(intake, "normalize_abbyy_for_demo_v2", normalize)
    monkeypatch.setattr(sql, "load_adf_task_master", lambda connection, expected: expected)
    monkeypatch.setattr(sql, "load_adf_asset_class_master", lambda connection, expected: expected)
    loads = []

    def load_catalogs(connection):
        loads.append(True)
        if drift and len(loads) > 1:
            return {
                **catalogs, "CTI": catalogs["CTI"].model_copy(update={
                    "source": catalogs["CTI"].source.model_copy(update={"sha256": "B" * 64}),
                }),
            }
        return catalogs

    monkeypatch.setattr(sql, "load_adf_canadian_task_masters", load_catalogs)
    monkeypatch.setattr(job, "load_sql_policy_references", lambda connection: references)
    captured = {}
    monkeypatch.setattr(sql, "persist_adf_results", lambda connection, **kwargs: captured.update(kwargs) or {})
    written = {}
    model = CandidateModel()
    def execute():
        return run(
            model, written, connection=object(), demo_recommendations=True, governed_sql_references=True,
            fresh_pdf_extraction=True, allow_provisional_pdf_recommendations=True,
            html_output_base_uri="https://cictaicusst.blob.core.windows.net/landing/capex/output/html",
            write_html=lambda uri, html: written.update({uri: html}),
        )

    if drift:
        with pytest.raises(ValueError, match="Canadian TaskMaster changed during inference"):
            execute()
        assert len(loads) == 2 and not captured
        assert not any(uri.endswith("review.html") for uri in written)
        return
    summary = execute()
    package = next(p for p in captured["packages"] if p.country_region == "CA")
    tasks = [t for t in captured["result"].task_determinations if t.package_id == package.package_id]
    assert tasks and all(t.canadian_catalog_selection.selected_catalog == expected for t in tasks)
    assert all(t.suggested_task_code is None for t in tasks) if expected is None else any(
        t.suggested_task_code == "0007" for t in tasks
    )
    assert captured["model_result"].task_determinations == captured["result"].task_determinations
    assert written[summary["reviewUri"]]["activeTaskCatalogs"] == {"MACS": ["0007"], "CTI": ["0007"]}
    assert set(written[summary["evidenceUri"]]["canadianTaskCatalogs"]) == {"MACS", "CTI"}
    assessments = [a for a in captured["result"].assessments if a.package_id == package.package_id]
    assert all(a.nuvolo_risk_flag and a.category_suggestion == "NUVOLO_RM" for a in assessments)
    assert package.nuvolo_context.work_order_no == "0001234"
    html = written[summary["htmlReviewUri"]]
    assert "Canadian catalog routing evidence" in html and "canadianCatalogSelection" in html
    assert f"MOCK {expected or 'CTI'} meaning" in html
    if expected is None:
        assert "MOCK MACS meaning" in html and "canadianTaskCandidates" in html
