import csv
import io
import json
import re
from pathlib import Path

import pytest

from tools import build_po_distribution_load as loader
from tools.build_capex_source_invoice_load import BEGIN_PAYLOAD, END_PAYLOAD
from tools.build_popa_context_load import REQUIRED, build_payload as build_context_payload


def _allocation(**changes):
    row = {
        "CountryRegion": "US", "System_Name": "USA", "System_Key": "01",
        "PO_Number": "000456", "PO_Line_Number": "0001",
        "PO_Invoice_Distribution_Number": "001",
        "Project_Number": "00012-A", "Site_Id": "00123", "Task_Type": "0007",
        "Bus_Entity": "001", "SourceFile": "source.csv", "SourceRow": 2,
    }
    return dict(row, **changes)


def _context(*rows):
    return {
        "schemaVersion": 1,
        "sourceFiles": [{"country": "US", "fileName": "source.csv", "sha256": "a" * 64},
                        {"country": "CA", "fileName": "canada.csv", "sha256": "b" * 64}],
        "sourceAllocations": list(rows or [_allocation()]),
    }


def _sql_payload(sql):
    block = sql.split(BEGIN_PAYLOAD, 1)[1].split(END_PAYLOAD, 1)[0]
    assert "DECLARE @Payload nvarchar(max) = CAST(N'' AS nvarchar(max));" in block
    chunks = re.findall(r"^SET @Payload = @Payload \+ N'((?:[^']|'')*)';$", block, re.MULTILINE)
    assert chunks
    assert all(len(chunk) <= loader.PAYLOAD_CHUNK_SIZE * 2 for chunk in chunks)
    assert max(map(len, block.splitlines())) <= loader.PAYLOAD_CHUNK_SIZE * 2 + 30
    return json.loads("".join(chunk.replace("''", "'") for chunk in chunks))


def test_multi_task_and_same_task_distributions_remain_separate_reference_evidence():
    data = loader.build_payload(_context(
        _allocation(),
        _allocation(PO_Invoice_Distribution_Number="002", Task_Type="0010", SourceRow=3),
        _allocation(PO_Invoice_Distribution_Number="003", SourceRow=4),
    ))
    rows = data["distributions"]
    assert len(rows) == 3
    assert [r["TaskCode"] for r in rows] == ["0007", "0010", "0007"]
    assert all(r["POLineNumber"] == "0001" and r["PONumber"] == "000456" for r in rows)
    assert all(r["ProjectId"] == "00012-A" and r["SiteId"] == "00123" for r in rows)
    assert all(r["SourceSystem"] == "USA:01" and r["SourceSha256"] == "a" * 64 for r in rows)
    assert all(set(r) == set(loader.FIELDS) for r in rows)
    assert all(r["ReviewStatus"] == "REFERENCE_EVIDENCE_ONLY" for r in data["review"])


def test_nullable_context_and_excluded_amounts_are_not_invented():
    row = _allocation(Project_Number=None, Site_Id="", Task_Type="NULL", Bus_Entity=None)
    row.update(Quantity="5", UnitCost="700", PO_Amount="3500", InvoiceAmount="25")
    record = loader.build_payload(_context(row))["distributions"][0]
    assert all(record[field] is None for field in loader.FACT_FIELDS)
    assert not {"Quantity", "UnitCost", "LineAmount", "PO_Amount", "InvoiceAmount"} & record.keys()


@pytest.mark.parametrize("field", [
    "PO_Invoice_Distribution_Number", "PO_Number", "PO_Line_Number", "System_Key", "System_Name",
])
def test_missing_composite_key_fails(field):
    with pytest.raises(ValueError, match="Missing required"):
        loader.build_payload(_context(_allocation(**{field: None})))


@pytest.mark.parametrize("field,value", [
    ("Task_Type", "0010"), ("Site_Id", "456"), ("Project_Number", None), ("Bus_Entity", "002"),
])
def test_same_key_conflicting_facts_fail_including_null(field, value):
    with pytest.raises(ValueError, match="Conflicting facts"):
        loader.build_payload(_context(_allocation(), _allocation(SourceRow=3, **{field: value})))


def test_identical_duplicates_keep_all_provenance_in_review_but_load_once():
    data = loader.build_payload(_context(_allocation(SourceRow=4), _allocation(SourceRow=2)))
    assert len(data["distributions"]) == 1 and data["distributions"][0]["SourceRow"] == 2
    assert [r["SourceRow"] for r in data["review"]] == [4, 2]
    assert data["review"][1]["DuplicateIdenticalFacts"] is True


def test_country_and_exact_combined_source_identity_scope_distinct_keys():
    data = loader.build_payload(_context(
        _allocation(), _allocation(System_Key="02"), _allocation(System_Name="usa"),
        _allocation(CountryRegion="CA", SourceFile="canada.csv"),
    ))
    assert len(data["distributions"]) == 4
    assert {r["SourceSystem"] for r in data["distributions"]} == {"USA:01", "USA:02", "usa:01"}
    with pytest.raises(ValueError, match="Ambiguous source"):
        loader.build_payload(_context(_allocation(System_Name="USA:west")))


@pytest.mark.parametrize("field,value,match", [
    ("PO_Line_Number", 1, "must be a string"),
    ("PO_Line_Number", "001 ", "boundary whitespace"),
    ("PO_Invoice_Distribution_Number", "x" * 129, "storage length"),
    ("PO_Number", "\U0001f600" * 65, "storage length"),
    ("SourceRow", True, "positive SQL int"),
    ("SourceRow", 0, "positive SQL int"),
    ("SourceFile", "unlisted.csv", "no matching"),
    ("CountryRegion", "EU", "US or CA"),
])
def test_invalid_identity_and_provenance_fail(field, value, match):
    with pytest.raises(ValueError, match=match):
        loader.build_payload(_context(_allocation(**{field: value})))


def test_uses_existing_context_builder_without_flattening_distribution_tasks(monkeypatch):
    source_rows = []
    for distribution, task in (("001", "0007"), ("002", "0010")):
        row = {field: "NULL" for field in REQUIRED}
        row.update(_allocation(PO_Invoice_Distribution_Number=distribution, Task_Type=task))
        row.update(Type_Order="4", Project_Name="Fixture project", Project_Type="Capital",
                   Project_Status="Approved", PO_Description="Equipment", Supplier_Name="Supplier")
        source_rows.append(row)
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(source_rows[0]))
    writer.writeheader()
    writer.writerows(source_rows)
    content = stream.getvalue().encode("utf-8-sig")
    monkeypatch.setattr(Path, "read_bytes", lambda self: content)
    context = build_context_payload([("US", Path("source.csv"))])
    assert context["issues"]  # The old flattened PO-line context is ambiguous by design.
    assert context["schemaVersion"] == 1
    assert context["sourceFiles"][0]["country"] == "US"
    assert context["sourceFiles"][0]["fileName"] == "source.csv"
    assert context["sourceFiles"][0]["rowCount"] == 2
    data = loader.build_payload(context)
    assert data["schemaVersion"] == 1 and data["sourceAllocationCount"] == 2
    assert all(r["SourceSha256"] == context["sourceFiles"][0]["sha256"] for r in data["distributions"])
    assert [r["TaskCode"] for r in data["distributions"]] == ["0007", "0010"]
    assert [r["POLineNumber"] for r in data["distributions"]] == ["0001", "0001"]


def test_standalone_preview_payload_is_lossless_and_never_contains_other_writes():
    payload = loader.build_payload(_context(_allocation(PO_Number="O'Brien")))
    sql = loader.render_sql(loader.TEMPLATE.read_text(encoding="utf-8"), payload)
    assert _sql_payload(sql) == payload
    assert sql.count("DECLARE @ApplyChanges bit = 0;") == 1
    assert ":r " not in sql and "sqlcmd" not in sql.lower().split("--", 1)[0]
    assert "WITH (UPDLOCK,HOLDLOCK)" in sql
    assert "EXCEPT" in sql and "IF EXISTS (SELECT 1 FROM #DistributionIssues)" in sql
    assert "UPDATE ref.PurchaseOrderDistribution" not in sql
    assert "DELETE " not in sql and "MERGE " not in sql
    assert not re.search(r"\b(?:INSERT|UPDATE|ALTER TABLE)\s+(?:prep|capex)\.", sql, re.I)


def test_existing_padded_key_is_flagged_during_preview_not_just_apply_readback():
    sql = loader.TEMPLATE.read_text(encoding="utf-8")
    conflict = sql.split("Existing distribution facts disagree", 1)[1].split(
        "SELECT @NewRows=COUNT_BIG(*)", 1)[0]
    for field in loader.KEY_FIELDS:
        assert f"CONVERT(varbinary(max),t.{field})" in conflict
        assert f"CONVERT(varbinary(max),s.{field})" in conflict


def test_exact_case_distinct_ids_and_interior_source_text_are_preserved():
    context = _context(
        _allocation(PO_Number="PO-A", System_Name="ERP  North America"),
        _allocation(PO_Number="po-a", System_Name="ERP  North America"),
        _allocation(PO_Invoice_Distribution_Number="a"),
        _allocation(PO_Invoice_Distribution_Number="A"),
    )
    records = loader.build_payload(context)["distributions"]
    assert len(records) == 4
    assert {r["PONumber"] for r in records} == {"PO-A", "po-a", "000456"}
    assert {r["SourceSystem"] for r in records} == {"ERP  North America:01", "USA:01"}
    assert {r["DistributionNumber"] for r in records} == {"001", "a", "A"}


def test_migration_is_preview_first_nullable_positive_and_grants_are_scoped():
    sql = (loader.ROOT / "sql" / "migrations" / "022_create_po_distribution_reference.sql").read_text()
    preview_return = sql.index("IF @ApplyChanges=0")
    assert "DECLARE @ApplyChanges bit = 0;" in sql
    assert sql.index("GRANT SELECT ON OBJECT::ref.PurchaseOrderDistribution") > preview_return
    assert "GRANT UPDATE (PoDistributionReviewJson) ON OBJECT::capex.Assessment" in sql
    assert "GRANT UPDATE ON OBJECT::capex.Assessment" not in sql
    assert "GRANT INSERT" not in sql and "CREATE USER" not in sql
    assert "PoDistributionReviewJson nvarchar(max) NULL" in sql
    assert "PoDistributionReviewJson IS NULL OR ISJSON(PoDistributionReviewJson)=1" in sql
    assert "ALTER COLUMN Quantity decimal(19,4) NULL" in sql
    assert "ALTER COLUMN UnitCost decimal(19,4) NULL" in sql
    assert "(Quantity IS NULL OR Quantity>0)" in sql and "(UnitCost IS NULL OR UnitCost>0)" in sql
    assert "LineAmount>=0" in sql and "ALTER COLUMN LineAmount" not in sql
    assert "UNIQUE NONCLUSTERED" in sql
    key_bytes = 0
    for field in loader.KEY_FIELDS:
        column = re.search(
            rf"\b{field} nvarchar\((\d+)\) COLLATE Latin1_General_100_BIN2 NOT NULL", sql)
        assert column, f"{field} requires case-sensitive binary identity"
        key_bytes += int(column[1]) * 2
    assert key_bytes == 1224 and key_bytes <= 1700
    assert "Enable review only; never automatic capitalization" in sql
    assert "WHERE CategoryCode=N'CAPEX_POTENTIAL_BUNDLING'" in sql
    assert "ALTER TABLE prep." not in sql and "UPDATE prep." not in sql


def test_handoff_writes_three_reviewable_files_and_preserves_existing_outputs(monkeypatch):
    # In-memory filesystem: tests never write source data to a temp directory or repo.
    directory = loader.ROOT.parent / "synthetic-po-handoff"
    buffers = {}
    original_open = Path.open
    original_exists = Path.exists

    class Buffer(io.StringIO):
        def close(self):
            pass

    def open_file(path, mode="r", *args, **kwargs):
        if path.is_relative_to(directory):
            assert mode == "x"
            buffers[path.name] = Buffer()
            return buffers[path.name]
        return original_open(path, mode, *args, **kwargs)

    monkeypatch.setattr(Path, "open", open_file)
    monkeypatch.setattr(Path, "mkdir", lambda *args, **kwargs: None)
    monkeypatch.setattr(Path, "exists", lambda path: (
        path.name in buffers if path.is_relative_to(directory) else original_exists(path)))
    payload = loader.build_payload(_context())
    paths = loader.write_handoff(payload, directory)
    assert tuple(path.name for path in paths) == loader.OUTPUT_NAMES
    assert json.loads(buffers[loader.OUTPUT_NAMES[0]].getvalue()) == payload
    assert "DECLARE @ApplyChanges bit = 0;" in buffers[loader.OUTPUT_NAMES[1]].getvalue()
    assert _sql_payload(buffers[loader.OUTPUT_NAMES[1]].getvalue()) == {
        key: value for key, value in payload.items() if key != "review"}
    assert _sql_payload(buffers["po-distribution-reference-part-001-preview.sql"].getvalue())["distributions"] == payload["distributions"]
    csv_rows = list(csv.DictReader(io.StringIO(buffers[loader.OUTPUT_NAMES[2]].getvalue())))
    assert csv_rows[0]["POLineNumber"] == "0001" and csv_rows[0]["DistributionNumber"] == "001"
    with pytest.raises(FileExistsError):
        loader.write_handoff(payload, directory)
    with pytest.raises(ValueError, match="outside the repository"):
        loader.write_handoff(payload, loader.ROOT / "handoff")


def test_cli_csv_sources_use_existing_builder_and_explicit_output(monkeypatch):
    external = loader.ROOT.parent
    context = _context()
    calls = []
    monkeypatch.setattr(loader, "build_context_payload", lambda sources: (calls.append(sources) or context))
    monkeypatch.setattr(loader, "write_handoff", lambda payload, output: (
        calls.append((payload, output)) or tuple(output / name for name in loader.OUTPUT_NAMES)))
    monkeypatch.setattr("sys.argv", [
        "build_po_distribution_load", "--us-csv", str(external / "us.csv"),
        "--ca-csv", str(external / "ca.csv"), "--output-dir", str(external / "handoff"),
    ])
    assert loader.main() == 0
    assert calls[0] == [("US", external / "us.csv"), ("CA", external / "ca.csv")]
    assert calls[1][0]["distributions"][0]["DistributionNumber"] == "001"


def test_cli_audited_context_does_not_call_paused_csv_generator(monkeypatch):
    external = loader.ROOT.parent
    monkeypatch.setattr(Path, "read_text", lambda *args, **kwargs: json.dumps(_context()))
    monkeypatch.setattr(loader, "build_context_payload", lambda *args: pytest.fail("Unexpected CSV parsing"))
    monkeypatch.setattr(loader, "write_handoff", lambda payload, output: ())
    monkeypatch.setattr("sys.argv", [
        "build_po_distribution_load", "--context", str(external / "popa-context.json"),
        "--output-dir", str(external / "handoff"),
    ])
    assert loader.main() == 0


@pytest.mark.parametrize("quote_position", [998, 999, 1000])
def test_chunked_json_roundtrip_preserves_quotes_unicode_and_chunk_boundaries(quote_position):
    value = "x" * (quote_position - len('{"text":"')) + "'" + "é漢字\U0001f600\n" + "'" * 9000
    payload = {"text": value}
    encoded = json.dumps(payload, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    assert encoded[quote_position] == "'"
    sql = loader.render_sql(loader.TEMPLATE.read_text(encoding="utf-8"), payload)
    assert _sql_payload(sql) == payload
    assert len(encoded) > 8000
    assert sql.count("DECLARE @ApplyChanges bit = 0;") == 1
    assert sql.split(END_PAYLOAD, 1)[1] == loader.TEMPLATE.read_text(encoding="utf-8").split(END_PAYLOAD, 1)[1]


def test_small_complete_batches_partition_transport_without_losing_distribution_or_provenance():
    allocations = [
        _allocation(PO_Invoice_Distribution_Number=f"{number:04d}", SourceRow=number + 2,
                    CountryRegion="CA" if number % 2 else "US",
                    SourceFile="canada.csv" if number % 2 else "source.csv",
                    Project_Number="O'Brien漢字", Task_Type="0010" if number % 3 else "0007")
        for number in range(300)
    ]
    payload = loader.build_payload(_context(*allocations))
    template = loader.TEMPLATE.read_text(encoding="utf-8")
    parts = loader.render_sql_batches(template, payload)
    assert len(parts) > 1
    decoded = []
    for sql in parts.values():
        assert len(sql.encode("utf-16-le")) // 2 <= 50000
        assert max(map(len, sql.splitlines())) <= loader.PAYLOAD_CHUNK_SIZE * 2 + 30
        part = _sql_payload(sql)
        assert part["schemaVersion"] == 1
        assert part["sourceFiles"] == payload["sourceFiles"] and part["boundaries"] == payload["boundaries"]
        assert part["sourceAllocationCount"] == len(part["distributions"])
        assert sql.split(END_PAYLOAD, 1)[1] == template.split(END_PAYLOAD, 1)[1]
        assert sql.count("DECLARE @ApplyChanges bit = 0;") == 1
        decoded.extend(part["distributions"])
    assert decoded == payload["distributions"]
    assert len({tuple(row[field] for field in loader.KEY_FIELDS) for row in decoded}) == 300


def test_global_conflict_blocks_before_transport_split_and_large_manifest_fails():
    with pytest.raises(ValueError, match="Conflicting facts"):
        payload = loader.build_payload(_context(_allocation(), _allocation(Task_Type="0010")))
        loader.render_sql_batches(loader.TEMPLATE.read_text(encoding="utf-8"), payload)
    payload = loader.build_payload(_context())
    payload["boundaries"].append("x" * 50000)
    with pytest.raises(ValueError, match="exceeds"):
        loader.render_sql_batches(loader.TEMPLATE.read_text(encoding="utf-8"), payload)


def test_load_summary_is_last_grid_and_preview_blocker_count_precedes_rollback():
    sql = loader.TEMPLATE.read_text(encoding="utf-8")
    engine = sql.split("DECLARE @Engine nvarchar(max)=N'", 1)[1]
    summary = engine.rindex("SELECT CASE WHEN @ApplyChanges=0")
    assert engine.rindex("SELECT * FROM #DistributionIssues;") < summary
    assert engine.rindex("SELECT * FROM #Distributions ORDER BY") < summary
    assert engine.index("IF @ApplyChanges=0 ROLLBACK TRANSACTION;") > summary
    assert "SourceCandidates" in engine[summary:] and "Blockers" in engine[summary:]


def test_every_trim_resolves_mixed_derived_value_collations_explicitly():
    template = loader.TEMPLATE.read_text(encoding="utf-8")
    rendered = loader.render_sql(template, loader.build_payload(_context()))
    scripts = [template, rendered, *loader.render_sql_batches(
        template, loader.build_payload(_context())).values()]
    for sql in scripts:
        arguments = re.findall(r"\b(?:TRIM|LTRIM|RTRIM)\s*\(([^()]*)\)", sql, re.I)
        assert arguments
        assert all(re.fullmatch(r"v\.Value\s+COLLATE\s+Latin1_General_100_BIN2", argument)
                   for argument in arguments)
        assert "DATALENGTH(v.Value)<>DATALENGTH(TRIM(" in sql


def test_explicit_transport_refresh_preserves_json_csv_and_protects_audited_payload(monkeypatch):
    directory = loader.ROOT.parent / "synthetic-refresh"
    payload = loader.build_payload(_context())
    template = loader.TEMPLATE.read_text(encoding="utf-8")
    old_sql = loader._render_sql(template, {key: value for key, value in payload.items() if key != "review"})
    content = {
        loader.TEMPLATE: template,
        directory / loader.OUTPUT_NAMES[0]: json.dumps(payload),
        directory / loader.OUTPUT_NAMES[1]: old_sql,
    }
    outputs = {}

    class Buffer(io.StringIO):
        def close(self):
            pass

    def open_sql(path, mode, **kwargs):
        assert mode == "w" and path.suffix == ".sql"
        outputs[path] = Buffer()
        return outputs[path]

    monkeypatch.setattr(Path, "read_text", lambda path, **kwargs: content[path])
    monkeypatch.setattr(Path, "exists", lambda path: path in content or path == directory / loader.OUTPUT_NAMES[2])
    monkeypatch.setattr(Path, "open", open_sql)
    monkeypatch.setattr(Path, "mkdir", lambda *args, **kwargs: None)
    loader.write_handoff(payload, directory, refresh_transport=True)
    assert _sql_payload(outputs[directory / loader.OUTPUT_NAMES[1]].getvalue())["distributions"] == payload["distributions"]
    assert content[directory / loader.OUTPUT_NAMES[0]] == json.dumps(payload)
    altered = dict(payload, schemaVersion=2)
    with pytest.raises(ValueError, match="differs"):
        loader.write_handoff(altered, directory, refresh_transport=True)
    content[directory / loader.OUTPUT_NAMES[1]] = old_sql.replace(
        "DECLARE @ApplyChanges bit = 0;", "DECLARE @ApplyChanges bit = 1;")
    with pytest.raises(ValueError, match="edited apply control"):
        loader.write_handoff(payload, directory, refresh_transport=True)
