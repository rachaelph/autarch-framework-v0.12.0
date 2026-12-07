import json
from datetime import date
from decimal import Decimal

import pytest

from autarch.capex.demo_v2_contracts import (
    BudgetCurrencyConversion, BundlingDisposition, CapitalizationAssessment, NatureResult, PoDistributionReference,
)
from autarch.capex.demo_v2_distribution_bundling import (
    evaluate_distribution_bundling, match_po_distribution,
)
from autarch.capex.demo_v2_persistence import persist_demo_v2_results
from tests.test_capex_demo_v2_persistence import RecordingConnection
from tests.test_capex_demo_v2_potential_tags import screened_input
from tests.test_capex_demo_v2_sql_policy import references, GovernedModel


def allocation(distribution="1", task="1003", **updates):
    return PoDistributionReference(
        country_region="US", source_system="MACS:1", po_number="1008343", po_line_number="1",
        distribution_number=distribution, project_id="25CE0083", site_id="01293",
        task_code=task, source_file="MOCK_TEST_ONLY.csv", source_row=int(distribution),
        source_sha256="a" * 64, **updates,
    )


@pytest.fixture
def candidate_input(screened_input):
    package, result, _ = screened_input
    lines = [line.model_copy(update={
        "source_po_line_number": "1", "source_po_distribution_number": "1",
        "quantity": None, "unit_cost": None,
    }) for line in package.lines]
    package = package.model_copy(update={"po_number": "1008343", "lines": lines})
    tasks = [task.model_copy(update={
        "suggested_task_code": "1003", "resolution_status": "RESOLVED",
        "match_method": "LANGCHAIN", "unresolved_reason": None,
    }) for task in result.task_determinations]
    assessments = [CapitalizationAssessment(
        workflow_run_id=result.workflow_run_id, package_id=package.package_id,
        invoice_id=package.invoice_id, line_id=line.line_id, suggested_task_code="1003",
        nature_result="CAPITALIZABLE", repair_maintenance_indicator=False, never_capitalize_hit=False,
        recommendation="OPEX", outcome_category="SQL_GOVERNED_TEST_ONLY",
        category_suggestion="OPEX_BELOW_THRESHOLD", bundling_disposition="NOT_ELIGIBLE",
        rationale="MOCK TEST ONLY: independent USD line comparison.",
        used_llm=True, model_version="MOCK_TEST_ONLY", created_at_utc=package.created_at_utc,
        currency_conversion=BudgetCurrencyConversion(
            original_currency="USD", original_line_amount=Decimal(str(line.line_amount)),
            original_unit_cost=None, rate_to_usd=Decimal(1), line_amount_usd=Decimal(str(line.line_amount)),
            conversion_status="CONVERTED", policy_as_of_date=date(2026, 11, 23),
        ),
    ) for line in lines]
    return package, result.model_copy(update={"task_determinations": tasks, "assessments": assessments})


def test_exact_distribution_groups_once_without_inventing_prices_or_reclassifying(candidate_input):
    package, result = candidate_input
    evaluated = evaluate_distribution_bundling([package], result, [allocation(), allocation("2", "1007")])
    assert len(evaluated.bundle_groups) == 1
    group = evaluated.bundle_groups[0]
    assert group.total_amount == sum(line.line_amount for line in package.lines)
    assert group.currency == "USD" and group.threshold_amount is None
    assert all(member.quantity is None and member.unit_cost is None for member in group.members)
    assert all(item.bundling_disposition == "GROUPED" for item in evaluated.assessments)
    assert [item.recommendation for item in evaluated.assessments] == [item.recommendation for item in result.assessments]
    assert [item.category_suggestion for item in evaluated.assessments] == ["OPEX_BELOW_THRESHOLD"] * 2
    assert result.bundle_groups == [] and all(item.po_distribution_review is None for item in result.assessments)
    connection = RecordingConnection()
    persist_demo_v2_results(
        connection=connection, workflow_run_id=result.workflow_run_id,
        assessments=evaluated.assessments, groups=evaluated.bundle_groups,
    )
    member_rows = next(call[2] for call in connection.calls if call[0] == "executemany"
                       and "BundleCandidateMember" in call[1])
    assert all(row[5] is None and row[6] is None for row in member_rows)


def test_same_po_line_project_site_different_tasks_require_distribution_review(candidate_input):
    package, result = candidate_input
    package = package.model_copy(update={"lines": [
        line.model_copy(update={"source_po_distribution_number": None}) for line in package.lines
    ]})
    references = [allocation(), allocation("2", "1007")]
    evaluated = evaluate_distribution_bundling([package], result, references)
    assert evaluated.bundle_groups == []
    for assessment in evaluated.assessments:
        review = assessment.po_distribution_review
        assert review.status == "REVIEW" and review.selected is None
        assert [row.task_code for row in review.candidates] == ["1003", "1007"]
        assert assessment.bundling_disposition == "REVIEW"


def test_explicit_different_tasks_stay_separate_even_on_same_site_and_project(candidate_input):
    package, result = candidate_input
    package.lines[1].source_po_distribution_number = "2"
    result.assessments[1].suggested_task_code = "1007"
    result.task_determinations[1].suggested_task_code = "1007"
    evaluated = evaluate_distribution_bundling([package], result, [allocation(), allocation("2", "1007")])
    assert evaluated.bundle_groups == []
    assert all(item.bundling_disposition == "CANDIDATE" for item in evaluated.assessments)


@pytest.mark.parametrize("case", ["missing_line", "unknown_distribution", "same_task_multiple_allocations",
                                 "different_system", "task_conflict", "canada", "missing_fx", "nature",
                                 "nuvolo", "precision"])
def test_unsafe_allocations_never_create_financial_groups(candidate_input, case):
    package, result = candidate_input
    references = [allocation()]
    if case == "missing_line":
        for line in package.lines:
            line.source_po_line_number = None
    elif case == "unknown_distribution":
        for line in package.lines:
            line.source_po_distribution_number = "999"
    elif case == "same_task_multiple_allocations":
        references.append(allocation("2"))
        for line in package.lines:
            line.source_po_distribution_number = None
    elif case == "different_system":
        references.append(allocation().model_copy(update={"source_system": "OTHER:2"}))
    elif case == "task_conflict":
        references = [allocation(task="1007")]
    elif case == "canada":
        package.country_region = "CA"
        references = [allocation().model_copy(update={"country_region": "CA"})]
    elif case == "missing_fx":
        for item in result.assessments:
            item.currency_conversion = None
    elif case == "nature":
        for item in result.assessments:
            item.nature_result = "OPEX_BY_NATURE"
    elif case == "nuvolo":
        for item in result.assessments:
            item.nuvolo_risk_flag = True
    elif case == "precision":
        for line, item in zip(package.lines, result.assessments):
            line.line_amount = 100.00001
            item.currency_conversion = item.currency_conversion.model_copy(update={
                "original_line_amount": Decimal("100.00001"), "line_amount_usd": Decimal("100.00001"),
            })
    evaluated = evaluate_distribution_bundling([package], result, references)
    assert evaluated.bundle_groups == []
    assert all(item.bundling_disposition in {"REVIEW", "NOT_ELIGIBLE"} for item in evaluated.assessments)


def test_leading_zero_po_line_is_not_coerced_and_missing_context_is_review(candidate_input):
    package, _ = candidate_input
    line = package.lines[0].model_copy(update={"source_po_line_number": "01"})
    assert match_po_distribution(package, line, [allocation()]).status == "REVIEW"
    ref = allocation().model_copy(update={"site_id": None})
    assert match_po_distribution(package, package.lines[0], [ref]).status == "REVIEW"


@pytest.mark.parametrize("region", ["CA", "Europe"])
def test_us_allocation_cannot_be_selected_for_another_region(candidate_input, region):
    package, result = candidate_input
    package = package.model_copy(update={"country_region": region})
    evaluated = evaluate_distribution_bundling([package], result, [allocation()])
    assert not evaluated.bundle_groups
    assert all(item.po_distribution_review.selected is None for item in evaluated.assessments)


@pytest.mark.parametrize("region", ["US", "CA", "Europe"])
@pytest.mark.parametrize("nature", ["CAPITALIZABLE", "OPEX_BY_NATURE"])
def test_potential_category_can_review_unallocated_capital_costs_without_changing_accounting(
    candidate_input, references, region, nature,
):
    from autarch.capex.demo_v2_contracts import PotentialReviewTag
    from autarch.capex.demo_v2_llm_showcase import _AuditedProvider
    from autarch.capex.demo_v2_sql_policy import suggest_assessment_categories

    package, result = candidate_input
    package = package.model_copy(update={"country_region": region})
    references = references.model_copy(update={"outcome_categories": [
        row.model_copy(update={"enabled_for_demo": True}) for row in references.outcome_categories
    ]})
    result = result.model_copy(update={
        "assessments": [item.model_copy(update={
            "nature_result": NatureResult(nature), "line_amount_usd_meets_threshold": False,
            "bundling_disposition": BundlingDisposition.REVIEW,
        }) for item in result.assessments],
        "task_determinations": [task.model_copy(update={"potential_tags": [PotentialReviewTag(
            tag="POTENTIAL_BUNDLING", reason="MOCK TEST ONLY: installation cost review.",
            evidence=[{"lineId": task.line_id, "quote": package.lines[index].description}],
        )]}) for index, task in enumerate(result.task_determinations)],
    })

    class CategoryModel(GovernedModel):
        def complete(self, prompt, system=None):
            payload = json.loads(prompt)
            lines = []
            for item in payload["lineConstraints"]:
                supports = "CAPEX_POTENTIAL_BUNDLING" in item["allowedCategoryCodes"]
                assert supports is (nature == "CAPITALIZABLE")
                lines.append({
                    "packageId": item["packageId"], "lineId": item["lineId"],
                    "categorySuggestion": "CAPEX_POTENTIAL_BUNDLING" if supports else "OPEX_BY_NATURE",
                    "sourceQuote": next(line.description for line in package.lines if line.line_id == item["lineId"]),
                    "rationale": "MOCK TEST ONLY: potential review is not financial grouping.",
                })
            return json.dumps({"lines": lines})

    actual = suggest_assessment_categories(
        [package], result, references,
        _AuditedProvider(CategoryModel(), [], deployment="MOCK_TEST_ONLY", stage="ASSESSMENT_CATEGORY"),
    )
    assert actual.bundle_groups == result.bundle_groups == []
    assert [item.recommendation for item in actual.assessments] == ["OPEX"] * 2
    assert [item.bundling_disposition for item in actual.assessments] == ["REVIEW"] * 2
    assert all(item.po_distribution_review is None for item in actual.assessments)


@pytest.mark.parametrize("nuvolo", [False, True])
def test_aro_review_is_available_but_nuvolo_primary_does_not_erase_aro_evidence(
    candidate_input, references, nuvolo,
):
    from autarch.capex.demo_v2_contracts import PotentialReviewTag
    from autarch.capex.demo_v2_llm_showcase import _AuditedProvider
    from autarch.capex.demo_v2_sql_policy import suggest_assessment_categories

    package, result = candidate_input
    if nuvolo:
        package = package.model_copy(update={"source_references": {"Customer PO": "FWKD7260914"}})
    result = result.model_copy(update={"task_determinations": [
        task.model_copy(update={"potential_tags": [PotentialReviewTag(
            tag="POTENTIAL_ARO", reason="MOCK TEST ONLY: costs linked to tank removal.",
            evidence=[{"lineId": task.line_id, "quote": package.lines[index].description}],
        )]}) for index, task in enumerate(result.task_determinations)
    ]})

    class CategoryModel(GovernedModel):
        def complete(self, prompt, system=None):
            payload = json.loads(prompt)
            return json.dumps({"lines": [{
                "packageId": item["packageId"], "lineId": item["lineId"],
                "categorySuggestion": "NUVOLO_RM" if nuvolo else "ARO_TAG",
                "sourceQuote": next(line.description for line in package.lines if line.line_id == item["lineId"]),
                "rationale": "MOCK TEST ONLY: primary category is not an ARO liability.",
            } for item in payload["lineConstraints"]]})

    actual = suggest_assessment_categories(
        [package], result, references,
        _AuditedProvider(CategoryModel(), [], deployment="MOCK_TEST_ONLY", stage="ASSESSMENT_CATEGORY"),
    )
    assert actual.task_determinations == result.task_determinations
    assert [item.recommendation for item in actual.assessments] == ["OPEX"] * 2
    assert all(item.category_suggestion == ("NUVOLO_RM" if nuvolo else "ARO_TAG")
               for item in actual.assessments)


def test_primary_bundle_category_requires_recorded_allocation_group_not_keyword(candidate_input, references):
    from autarch.capex.demo_v2_llm_showcase import _AuditedProvider
    from autarch.capex.demo_v2_sql_policy import suggest_assessment_categories

    package, result = candidate_input
    references = references.model_copy(update={"outcome_categories": [
        row.model_copy(update={"enabled_for_demo": True}) for row in references.outcome_categories
    ]})
    grouped = evaluate_distribution_bundling([package], result, [allocation()])
    tagged = suggest_assessment_categories([package], grouped, references, _AuditedProvider(
        GovernedModel(), [], deployment="MOCK_TEST_ONLY", stage="ASSESSMENT_CATEGORY",
    ))
    assert [item.category_suggestion for item in tagged.assessments] == ["CAPEX_POTENTIAL_BUNDLING"] * 2
    assert [item.recommendation for item in tagged.assessments] == ["OPEX"] * 2
    ungrouped = suggest_assessment_categories([package], result, references, _AuditedProvider(
        GovernedModel(), [], deployment="MOCK_TEST_ONLY", stage="ASSESSMENT_CATEGORY",
    ))
    assert not any(item.category_suggestion == "CAPEX_POTENTIAL_BUNDLING" for item in ungrouped.assessments)
