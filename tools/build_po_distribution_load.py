"""Generate reference-only PO distributions; never connect to SQL or execute a load.

Use --context for an audited popa-context.json, or --us-csv/--ca-csv for
original snapshots. --output-dir must explicitly name an external handoff directory.
SourceSystem is the exact combined System_Name:System_Key identity.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path
from typing import Any

from tools.build_capex_source_invoice_load import BEGIN_PAYLOAD, END_PAYLOAD, render_sql as _render_sql
from tools.build_popa_context_load import build_payload as build_context_payload


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "sql" / "data" / "018_load_po_distribution_reference.sql"
OUTPUT_NAMES = (
    "po-distribution-reference.json",
    "po-distribution-reference-preview.sql",
    "po-distribution-reference-review.csv",
)
KEY_FIELDS = (
    "CountryRegion", "SourceSystem", "PONumber", "POLineNumber", "DistributionNumber",
)
FACT_FIELDS = ("ProjectId", "SiteId", "TaskCode", "BusinessUnit")
FIELDS = (*KEY_FIELDS, *FACT_FIELDS, "SourceFile", "SourceRow", "SourceSha256")
LIMITS = {
    "CountryRegion": 100, "SourceSystem": 128, "PONumber": 128,
    "POLineNumber": 128, "DistributionNumber": 128, "ProjectId": 128,
    "SiteId": 128, "TaskCode": 256, "BusinessUnit": 100, "SourceFile": 1024,
}
PAYLOAD_CHUNK_SIZE = 1000
MAX_BATCH_UNITS = 50000


def render_sql(template: str, payload: dict[str, Any]) -> str:
    """Bound each source literal; concatenate onto MAX so no intermediate truncates."""
    encoded = json.dumps(payload, ensure_ascii=True, sort_keys=True,
                         separators=(",", ":"), allow_nan=False)
    chunks = [encoded[start:start + PAYLOAD_CHUNK_SIZE]
              for start in range(0, len(encoded), PAYLOAD_CHUNK_SIZE)]
    declaration = (
        BEGIN_PAYLOAD + "\n"
        "DECLARE @Payload nvarchar(max) = CAST(N'' AS nvarchar(max));\n"
        + "".join("SET @Payload = @Payload + N'" + chunk.replace("'", "''") + "';\n"
                  for chunk in chunks)
        + END_PAYLOAD
    )
    validated = _render_sql(template, {})
    return re.sub(re.escape(BEGIN_PAYLOAD) + r".*?" + re.escape(END_PAYLOAD),
                  lambda _: declaration, validated, count=1, flags=re.DOTALL)


def render_sql_batches(template: str, payload: dict[str, Any]) -> dict[str, str]:
    """Partition transport only, after global key/fact validation by build_payload."""
    records = payload["distributions"]
    counts: dict[tuple[str, ...], int] = {}
    for row in payload.get("review", records):
        key = tuple(row[field] for field in KEY_FIELDS)
        counts[key] = counts.get(key, 0) + 1
    common = {key: value for key, value in payload.items()
              if key not in {"review", "distributions", "sourceAllocationCount"}}

    def script_for(rows: list[dict[str, Any]]) -> str:
        return render_sql(template, dict(common, distributions=rows,
                          sourceAllocationCount=sum(counts[tuple(row[field] for field in KEY_FIELDS)]
                                                    for row in rows)))

    parts = {}
    start = 0
    while start < len(records) or (not records and not parts):
        low, high = 1, len(records) - start
        best = script_for(records[start:start + 1])
        if len(best.encode("utf-16-le")) // 2 > MAX_BATCH_UNITS:
            raise ValueError("One distribution plus template/manifest exceeds the SQL editor batch limit")
        length = min(1, len(records) - start)
        while low <= high:
            middle = (low + high) // 2
            candidate = script_for(records[start:start + middle])
            if len(candidate.encode("utf-16-le")) // 2 <= MAX_BATCH_UNITS:
                best, length = candidate, middle
                low = middle + 1
            else:
                high = middle - 1
        parts[f"po-distribution-reference-part-{len(parts) + 1:03d}-preview.sql"] = best
        start += length
        if not records:
            break
    return parts


def _text(value: Any, field: str, *, required: bool = False) -> str | None:
    if value is None or value == "" or (isinstance(value, str) and value.upper() == "NULL"):
        if required:
            raise ValueError(f"Missing required key/provenance field {field}")
        return None
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a string; numeric coercion loses source identity")
    if value != value.strip() or "\x00" in value:
        raise ValueError(f"{field} contains boundary whitespace or NUL; obtain audited source facts")
    if len(value.encode("utf-16-le")) // 2 > LIMITS.get(field, 128):
        raise ValueError(f"{field} exceeds SQL storage length")
    return value


def build_payload(context: dict[str, Any]) -> dict[str, Any]:
    """Retain distribution identity and nullable source facts, not financial amounts."""
    if context.get("schemaVersion") != 1:
        raise ValueError("Expected audited POPA context schemaVersion 1")
    files = context.get("sourceFiles")
    allocations = context.get("sourceAllocations")
    if not isinstance(files, list) or not files or not isinstance(allocations, list):
        raise ValueError("Expected sourceFiles and sourceAllocations from the POPA context")
    hashes: dict[tuple[str, str], str] = {}
    for source in files:
        country = source.get("country")
        if country not in {"US", "CA"}:
            raise ValueError("Source country must explicitly be US or CA")
        filename = _text(source.get("fileName"), "SourceFile", required=True)
        digest = source.get("sha256")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", digest):
            raise ValueError("Source file requires a SHA-256 digest")
        file_key = (country, filename)
        if file_key in hashes:
            raise ValueError("Duplicate source file manifest identity")
        hashes[file_key] = digest.lower()

    records: dict[tuple[str, ...], dict[str, Any]] = {}
    review = []
    for allocation in allocations:
        country = allocation.get("CountryRegion")
        if country not in {"US", "CA"}:
            raise ValueError("Allocation country must explicitly be US or CA")
        name = _text(allocation.get("System_Name"), "System_Name", required=True)
        system_key = _text(allocation.get("System_Key"), "System_Key", required=True)
        if ":" in name or ":" in system_key:
            raise ValueError("Ambiguous source identity: System_Name/System_Key must not contain ':'")
        identity = f"{name}:{system_key}"
        row = {
            "CountryRegion": country,
            "SourceSystem": _text(identity, "SourceSystem", required=True),
            "PONumber": _text(allocation.get("PO_Number"), "PONumber", required=True),
            "POLineNumber": _text(allocation.get("PO_Line_Number"), "POLineNumber", required=True),
            "DistributionNumber": _text(
                allocation.get("PO_Invoice_Distribution_Number"), "DistributionNumber", required=True),
            "ProjectId": _text(allocation.get("Project_Number"), "ProjectId"),
            "SiteId": _text(allocation.get("Site_Id"), "SiteId"),
            "TaskCode": _text(allocation.get("Task_Type"), "TaskCode"),
            "BusinessUnit": _text(allocation.get("Bus_Entity"), "BusinessUnit"),
            "SourceFile": _text(allocation.get("SourceFile"), "SourceFile", required=True),
            "SourceRow": allocation.get("SourceRow"),
        }
        if type(row["SourceRow"]) is not int or not 1 <= row["SourceRow"] <= 2147483647:
            raise ValueError("SourceRow must be a positive SQL int")
        file_key = (country, row["SourceFile"])
        if file_key not in hashes:
            raise ValueError("Allocation has no matching source file hash/country")
        row["SourceSha256"] = hashes[file_key]
        key = tuple(row[field] for field in KEY_FIELDS)
        existing = records.get(key)
        if existing is not None and any(existing[field] != row[field] for field in FACT_FIELDS):
            raise ValueError(f"Conflicting facts for distribution key {key!r}; no first-row selection")
        if existing is None:
            records[key] = row
        elif (row["SourceFile"], row["SourceRow"]) < (existing["SourceFile"], existing["SourceRow"]):
            records[key] = row
        review.append(dict(row, ReviewStatus="REFERENCE_EVIDENCE_ONLY",
                           DuplicateIdenticalFacts=existing is not None))
    return {
        "schemaVersion": 1, "sourceFiles": files,
        "distributions": [records[key] for key in sorted(records)],
        "review": review,
        "sourceAllocationCount": len(allocations),
        "boundaries": [
            "PO distributions are reference evidence, never confirmed invoice coding.",
            "Distinct distribution IDs remain separate even when task/site/project match.",
            "No PO commitment or invoice amounts, quantities, unit prices or USD facts are invented or summed.",
            "Insert-only: conflicting existing facts block the batch; no overwrite or automatic retirement.",
            "SourceSystem is exact System_Name:System_Key; matching is case-sensitive. Delimiter collisions fail.",
            "Identical duplicate facts are deduplicated; every source row remains in the review CSV.",
        ],
    }


def write_handoff(payload: dict[str, Any], directory: Path, *,
                  refresh_transport: bool = False) -> tuple[Path, ...]:
    """Write fresh outputs, or explicitly refresh SQL transport against audited JSON."""
    directory = directory.resolve()
    if directory.is_relative_to(ROOT):
        raise ValueError("Keep source data and generated handoffs outside the repository")
    paths = tuple(directory / name for name in OUTPUT_NAMES)
    if not refresh_transport and (any(path.exists() for path in paths)
                                  or (directory / "sql-batches").exists()):
        raise FileExistsError("Use a fresh handoff directory; reviewed outputs are never overwritten")
    template = TEMPLATE.read_text(encoding="utf-8")
    if refresh_transport:
        if not all(path.exists() for path in paths):
            raise FileNotFoundError("Transport refresh requires an existing complete handoff")
        if json.loads(paths[0].read_text(encoding="utf-8")) != payload:
            raise ValueError("Regenerated source payload differs from the audited handoff; no overwrite")
        existing_sql = paths[1].read_text(encoding="utf-8")
        if existing_sql.count("DECLARE @ApplyChanges bit = 0;") != 1:
            raise ValueError("Transport refresh refuses to overwrite an edited apply control")
    sql_payload = {key: value for key, value in payload.items() if key != "review"}
    script = render_sql(template, sql_payload)
    batches = render_sql_batches(template, payload)
    batch_directory = directory / "sql-batches"
    if refresh_transport and batch_directory.exists():
        unexpected = {path.name for path in batch_directory.glob("po-distribution-reference-part-*-preview.sql")} - batches.keys()
        if unexpected:
            raise ValueError("Existing SQL batch names differ; use a fresh handoff directory")
    directory.mkdir(parents=True, exist_ok=True)
    if not refresh_transport:
        with paths[0].open("x", encoding="utf-8") as stream:
            stream.write(json.dumps(payload, indent=2, ensure_ascii=True, allow_nan=False) + "\n")
        with paths[2].open("x", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=(*FIELDS, "ReviewStatus", "DuplicateIdenticalFacts"))
            writer.writeheader()
            writer.writerows(payload["review"])
    with paths[1].open("w" if refresh_transport else "x", encoding="utf-8", newline="\n") as stream:
        stream.write(script)
    batch_directory.mkdir(parents=True, exist_ok=True)
    for name, batch in batches.items():
        with (batch_directory / name).open("w" if refresh_transport else "x",
                                           encoding="utf-8", newline="\n") as stream:
            stream.write(batch)
    return paths


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context", type=Path, help="Audited popa-context.json (exclusive with CSV inputs)")
    parser.add_argument("--us-csv", type=Path)
    parser.add_argument("--ca-csv", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--refresh-transport", action="store_true",
                        help="Explicitly refresh existing SQL only after exact audited JSON equality; preserve JSON/CSV")
    args = parser.parse_args()
    sources = [(country, path) for country, path in (("US", args.us_csv), ("CA", args.ca_csv)) if path]
    if bool(args.context) == bool(sources):
        parser.error("Choose --context OR at least one of --us-csv/--ca-csv")
    inputs = [args.context] if args.context else [path for _, path in sources]
    if any(path.resolve().is_relative_to(ROOT) for path in inputs):
        parser.error("Source data must remain outside the repository")
    context = (json.loads(args.context.read_text(encoding="utf-8-sig")) if args.context
               else build_context_payload(sources))
    payload = build_payload(context)
    paths = (write_handoff(payload, args.output_dir, refresh_transport=True) if args.refresh_transport
             else write_handoff(payload, args.output_dir))
    for path in paths:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
