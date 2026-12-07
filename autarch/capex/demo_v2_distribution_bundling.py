"""PO allocations are reference evidence, never confirmed invoice coding."""
from __future__ import annotations

import json
from collections import defaultdict
from decimal import Decimal
from typing import Sequence

from .demo_v2_contracts import (
    BundleCandidateGroup, BundleCandidateMember, BundlingDisposition,
    DemoWorkflowResult, NatureResult, PoDistributionReference, PoDistributionReview,
    derive_bundle_group_id,
)
from .demo_v2_normalization import NormalizedInvoiceLine, NormalizedInvoicePackage
from .demo_v2_reference import canonical_sha256
from .persistence import DatabaseConnection


DISTRIBUTION_BUNDLING_VERSION = "po-distribution-candidates-v1"


def load_po_distributions(connection: DatabaseConnection) -> list[PoDistributionReference]:
    cursor = connection.cursor()
    try:
        cursor.execute("""
            SELECT CountryRegion AS countryRegion, SourceSystem AS sourceSystem,
                PONumber AS poNumber, POLineNumber AS poLineNumber,
                DistributionNumber AS distributionNumber, ProjectId AS projectId,
                SiteId AS siteId, TaskCode AS taskCode, BusinessUnit AS businessUnit,
                SourceFile AS sourceFile, SourceRow AS sourceRow, SourceSha256 AS sourceSha256
            FROM ref.PurchaseOrderDistribution
            ORDER BY CountryRegion, SourceSystem, PONumber, POLineNumber, DistributionNumber
            FOR JSON PATH, INCLUDE_NULL_VALUES;
        """)
        rows = json.loads("".join(str(row[0]) for row in cursor.fetchall()))
        if not isinstance(rows, list) or not rows:
            raise ValueError("PO distribution reference is empty; preview/apply its reviewed SQL handoff first.")
        references = [PoDistributionReference.model_validate(row) for row in rows]
        keys = [(row.country_region, row.source_system, row.po_number,
                 row.po_line_number, row.distribution_number) for row in references]
        if len(set(keys)) != len(keys):
            raise ValueError("PO distribution reference contains duplicate allocation identities.")
        cursor.execute("""
            SELECT COL_LENGTH(N'capex.Assessment', N'PoDistributionReviewJson'),
                HAS_PERMS_BY_NAME(N'capex.Assessment', 'OBJECT', 'UPDATE',
                    N'PoDistributionReviewJson', 'COLUMN'),
                (SELECT COUNT(*) FROM sys.columns
                 WHERE object_id=OBJECT_ID(N'capex.BundleCandidateMember')
                    AND name IN (N'Quantity', N'UnitCost') AND is_nullable=1);
        """)
        schema = cursor.fetchone()
        if schema is None or schema[0] is None or schema[1] != 1 or schema[2] != 2:
            raise ValueError("Apply reviewed migration 022 before enabling distribution bundling.")
        return references
    finally:
        try:
            connection.rollback()
        finally:
            cursor.close()


def _country(package: NormalizedInvoicePackage) -> str | None:
    region = package.country_region.strip().casefold()
    if region in {"ca", "can", "canada"}:
        return "CA"
    if region in {"us", "usa", "united states", "north america"}:
        return "US"
    return None


def match_po_distribution(
    package: NormalizedInvoicePackage, line: NormalizedInvoiceLine,
    references: Sequence[PoDistributionReference],
) -> PoDistributionReview:
    country = _country(package)
    if country is None:
        return PoDistributionReview(
            status="NOT_APPLICABLE",
            reason="NA PO references require verified US or Canadian region; no cross-region allocation fallback.",
        )
    po = line.source_purchase_order or package.po_number
    candidates = [row for row in references if row.country_region == country and row.po_number == po]
    if line.source_po_system:
        candidates = [row for row in candidates if row.source_system == line.source_po_system]
    if line.source_po_line_number:
        candidates = [row for row in candidates if row.po_line_number == line.source_po_line_number]
    if line.source_po_distribution_number:
        candidates = [row for row in candidates if row.distribution_number == line.source_po_distribution_number]
    if not po or not line.source_po_line_number:
        reason = "Original invoice PO and PO-line identity required; no description/model-based allocation selection."
    elif not candidates:
        reason = "No exact PO allocation reference matches the original invoice identifiers."
    elif len(candidates) != 1:
        reason = "Distribution selection required: multiple legitimate allocations; no arbitrary task or amount split."
    else:
        selected = candidates[0]
        if not all((selected.task_code, selected.site_id, selected.project_id)):
            reason = "Matched allocation lacks task, project or site; financial grouping requires review."
        else:
            return PoDistributionReview(
                status="MATCHED", reason="Unique exact PO-line allocation reference; not confirmed invoice coding.",
                candidates=candidates, selected=selected,
            )
    return PoDistributionReview(status="REVIEW", reason=reason, candidates=candidates)


def evaluate_distribution_bundling(
    packages: Sequence[NormalizedInvoicePackage], result: DemoWorkflowResult,
    references: Sequence[PoDistributionReference],
) -> DemoWorkflowResult:
    if result.bundle_groups:
        raise ValueError("Distribution bundling cannot mix with pre-existing bundle decisions.")
    sources = {(package.package_id, line.line_id): (package, line)
               for package in packages for line in package.lines}
    assessments = {(item.package_id, item.line_id): item for item in result.assessments}
    tasks = {(item.package_id, item.line_id): item for item in result.task_determinations}
    if len(sources) != sum(len(package.lines) for package in packages) \
            or len(assessments) != len(result.assessments) or sources.keys() != assessments.keys() \
            or sources.keys() != tasks.keys():
        raise ValueError("Distribution bundling requires unique, complete source/assessment line coverage.")
    candidates = defaultdict(list)
    updated = {}
    for key, item in assessments.items():
        package, line = sources[key]
        review = match_po_distribution(package, line, references)
        disposition = BundlingDisposition.NOT_ELIGIBLE
        reason = review.reason
        selected = review.selected
        if review.status == "REVIEW":
            disposition = BundlingDisposition.REVIEW
        elif selected is not None:
            if _country(package) == "CA":
                reason += " Canadian financial grouping remains review-only; task-catalog selection does not authorize financial grouping."
                disposition = BundlingDisposition.REVIEW
            elif item.suggested_task_code != selected.task_code \
                    or tasks[key].resolution_status != "RESOLVED" \
                    or tasks[key].suggested_task_code != selected.task_code:
                reason += " Suggested task disagrees with existing PO task; confirm coding before grouping."
                disposition = BundlingDisposition.REVIEW
            elif item.nature_result != NatureResult.CAPITALIZABLE or item.never_capitalize_hit \
                    or item.repair_maintenance_indicator or item.nuvolo_risk_flag:
                reason += " Accounting nature/Nuvolo rules do not support this capital candidate."
            elif item.currency_conversion is None or item.currency_conversion.line_amount_usd is None:
                reason += " Approved USD conversion unavailable; financial grouping requires review."
                disposition = BundlingDisposition.REVIEW
            elif item.currency_conversion.original_currency != line.currency \
                    or item.currency_conversion.original_line_amount != Decimal(str(line.line_amount)):
                raise ValueError("Bundle USD evidence differs from the original invoice line.")
            elif line.line_amount <= 0 or any(
                value is not None and (Decimal(str(value)) != Decimal(str(value)).quantize(Decimal("0.0001")))
                for value in (line.line_amount, line.quantity, line.unit_cost)
            ) or (line.quantity is not None and line.quantity <= 0) \
                    or (line.unit_cost is not None and line.unit_cost < 0):
                reason += " Amounts cannot be persisted losslessly as positive native candidate evidence."
                disposition = BundlingDisposition.REVIEW
            else:
                disposition = BundlingDisposition.CANDIDATE
                group_key = (selected.country_region, selected.source_system, selected.task_code,
                             selected.site_id, selected.project_id, line.currency)
                candidates[group_key].append(key)
        updated[key] = item.model_copy(update={
            "po_distribution_review": review.model_copy(update={"reason": reason}),
            "bundling_disposition": disposition, "bundle_group_id": None,
        })

    groups = []
    for group_key, keys in sorted(candidates.items()):
        if len(keys) < 2:
            continue
        country, system, task, site, project, currency = group_key
        group_id = derive_bundle_group_id(
            result.workflow_run_id, canonical_sha256([country, system, task]), site, project, currency,
        )
        members = [BundleCandidateMember(
            package_id=key[0], invoice_id=assessments[key].invoice_id, line_id=key[1],
            quantity=sources[key][1].quantity, unit_cost=sources[key][1].unit_cost,
            line_amount=sources[key][1].line_amount,
        ) for key in sorted(keys)]
        native_total = sum((Decimal(str(member.line_amount)) for member in members), Decimal(0))
        citations = [f"po-distribution-snapshot:{canonical_sha256([row.model_dump(mode='json', by_alias=True) for row in references])}"]
        groups.append(BundleCandidateGroup(
            workflow_run_id=result.workflow_run_id, bundle_group_id=group_id,
            suggested_task_code=task, site_id=site, project_id=project, currency=currency,
            total_amount=float(native_total), threshold_amount=None,
            disposition=BundlingDisposition.CANDIDATE, members=members,
            rationale="Potential single-asset review only: supported current-run invoice allocations share "
                      "task, site, project, country, source system and currency. Original invoice amounts "
                      "are counted once. PO commitments, future expenditure and unallocated splits are "
                      "not included. No threshold exception or accounting reclassification is asserted.",
            policy_citations=citations, policy_version=DISTRIBUTION_BUNDLING_VERSION,
            created_at_utc=result.completed_at_utc,
        ))
        for key in keys:
            updated[key] = updated[key].model_copy(update={
                "bundling_disposition": BundlingDisposition.GROUPED, "bundle_group_id": group_id,
            })
    return result.model_copy(update={
        "assessments": [updated[(item.package_id, item.line_id)] for item in result.assessments],
        "bundle_groups": groups,
    })
