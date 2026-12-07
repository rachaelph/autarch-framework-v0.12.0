"""Opt-in ADF source-to-GPT batch with explicit SQL/review persistence."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from datetime import datetime, timezone
from typing import Callable, Mapping, Optional, Sequence

from ..errors import ModelError
from ..intelligence.base import ModelProvider
from .demo_v2_contracts import (
    CapitalizationAssessment, DemoWorkflowRequest, DemoWorkflowResult,
    BundlingDisposition, CapitalizationRecommendation, NatureResult,
    PersistenceCounts, TaskDetermination, TaskMatchMethod, TaskResolutionStatus, CanadianTaskCandidate,
    WorkflowExecutionStatus, WorkflowPackageSummary,
)
from .demo_v2_asset_classes import AssetClassMaster, is_eu_invoice, load_asset_class_master
from .demo_v2_canada_tasks import is_canadian_invoice, select_canadian_catalog
from .demo_v2_distribution_bundling import (
    DISTRIBUTION_BUNDLING_VERSION, evaluate_distribution_bundling, load_po_distributions,
)
from .demo_v2_potential_tags import (
    POTENTIAL_TAG_PROMPT_VERSION, SQL_POTENTIAL_TAG_PROMPT_VERSION, screen_potential_tags,
)
from .demo_v2_llm_showcase import _AuditedProvider
from .demo_v2_intake import _join, _validate_base, _write_artifact, prepare_intake, read_source
from .demo_v2_job import _package_from_payload, run_demo_v2_workflow
from .demo_v2_llm_decisions import SqlLlmDecisionWorkflow
from .demo_v2_normalization import NormalizedInvoicePackage
from .demo_v2_translation import AzureNmtTranslator, DescriptionTranslator, translate_invoice_packages
from .demo_v2_review_visual import build_review_snapshot, render_review_visual, write_review_html
from .demo_v2_reference import DemoPolicySnapshot, TaskMasterSnapshot, canonical_sha256
from .demo_v2_sql_policy import (
    SqlPolicyReferences, assess_governed_invoice, convert_line_to_usd, load_sql_policy_references,
    suggest_assessment_categories,
)
from .persistence import DatabaseConnection


class AdfDecisionWorkflow(SqlLlmDecisionWorkflow):
    adf_context: Optional[dict[str, object]] = None
    governed_references: SqlPolicyReferences | None = None
    canadian_catalogs: dict[str, TaskMasterSnapshot] | None = None

    def resolve(self, package: NormalizedInvoicePackage, request: DemoWorkflowRequest) -> list[TaskDetermination]:
        if not is_canadian_invoice(package):
            return super().resolve(package, request)
        if self.canadian_catalogs is None:
            raise ValueError("Canadian suggestions require separate governed MACS and CTI TaskMaster snapshots.")
        selection = select_canadian_catalog(package)
        catalogs = [selection.selected_catalog] if selection.selected_catalog else ["MACS", "CTI"]
        determinations = {
            catalog: self.resolve_tasks(package, request, self.canadian_catalogs[catalog])
            for catalog in catalogs
        }
        if selection.selected_catalog:
            return [
                TaskDetermination.model_validate({
                    **item.model_dump(mode="python"),
                    "canadian_catalog_selection": selection,
                    "rationale": f"Catalog {selection.selected_catalog}: {selection.reason} {item.rationale}",
                    "evidence_refs": [*item.evidence_refs, f"catalog:{selection.selected_catalog}",
                                      f"catalog-routing:{selection.rule_version}"],
                }) for item in determinations[selection.selected_catalog]
            ]
        by_catalog = {
            catalog: {item.line_id: item for item in items} for catalog, items in determinations.items()
        }
        digest = canonical_sha256({
            catalog: snapshot.model_dump(mode="json", by_alias=True)
            for catalog, snapshot in self.canadian_catalogs.items()
        })
        results = []
        for line in package.lines:
            alternatives = [CanadianTaskCandidate(
                catalog=catalog, task_code=by_catalog[catalog][line.line_id].suggested_task_code,
                description=by_catalog[catalog][line.line_id].suggested_asset_class,
                confidence=by_catalog[catalog][line.line_id].confidence,
                rationale=by_catalog[catalog][line.line_id].rationale,
                task_master_sha256=by_catalog[catalog][line.line_id].task_master_sha256,
            ) for catalog in ("MACS", "CTI")]
            results.append(TaskDetermination(
                workflow_run_id=request.workflow_run_id, package_id=package.package_id,
                invoice_id=package.invoice_id, line_id=line.line_id,
                resolution_status=TaskResolutionStatus.REVIEW, match_method=TaskMatchMethod.REVIEW,
                confidence=0, unresolved_reason=selection.reason,
                rationale=selection.reason + " " + "; ".join(
                    f"{item.catalog}: {item.task_code or 'no supported task'}" for item in alternatives
                ),
                evidence_refs=list(dict.fromkeys([
                    ref for items in by_catalog.values() for ref in items[line.line_id].evidence_refs
                ])),
                task_master_sha256=digest, task_master_version=selection.rule_version,
                model_deployment=self.deployment, prompt_version=request.task_prompt_version,
                created_at_utc=request.requested_at_utc,
                canadian_catalog_selection=selection, canadian_task_candidates=alternatives,
            ))
        return results

    def assess(
        self, package: NormalizedInvoicePackage, tasks: Sequence[TaskDetermination],
        policy: DemoPolicySnapshot, request: DemoWorkflowRequest,
    ) -> list[CapitalizationAssessment]:
        if self.governed_references is None:
            return super().assess(package, tasks, policy, request)
        provider = _AuditedProvider(
            self.provider, self.calls, deployment=self.deployment,
            stage="ACCOUNTING_DECISION", package_id=package.package_id,
        )
        assessments, batch = assess_governed_invoice(
            package, tasks, self.governed_references, provider, request,
            allow_demo=self.demo_recommendations,
        )
        self.accounting_decisions[package.package_id] = batch
        return assessments

    def expected_classification_calls(self) -> int:
        return len(self.sources) + sum(
            self.canadian_catalogs is not None and is_canadian_invoice(package)
            and select_canadian_catalog(package).selected_catalog is None
            for package in self.sources.values()
        )

    def finish(self, result: DemoWorkflowResult) -> None:
        if self.governed_references is None:
            return super().finish(result)
        accepted = [call for call in self.calls if call.response is not None and call.validation_error is None]
        if result.status != "SUCCEEDED" or len(self.accounting_decisions) != len(self.sources) \
                or sum(call.stage in {"TASK_SUGGESTION", "ASSET_CLASS_SUGGESTION"} for call in accepted) \
                    != self.expected_classification_calls() \
                or sum(call.stage == "ACCOUNTING_DECISION" for call in accepted) != len(self.sources) \
                or any(call.stage == "BUNDLE_DECISION" for call in self.calls):
            raise ValueError("The complete SQL-governed classification/accounting workflow did not succeed.")
        self.complete = True

    def evidence(self, result: DemoWorkflowResult) -> dict[str, object]:
        payload = super().evidence(result)
        payload["provenance"] = f"ORIGINAL_SOURCE_DEMO_WITH_UNAPPROVED_POLICY:{result.workflow_run_id}"
        if self.adf_context is not None:
            payload.update(self.adf_context)
        if self.governed_references is not None:
            payload.update(
                bundlingMaxAttempts=0, bundlingEligibilityAuthority=(
                    "EXACT_PO_DISTRIBUTION_REFERENCE_CURRENT_RUN_ONLY"
                    if self.adf_context and self.adf_context.get("distributionBundling")
                    else "DEFERRED_NOT_EVALUATED"
                ),
                decisionPromptVersions={
                    "accounting": "adf-sql-governed-accounting-v3-usd-only",
                    "potentialTags": SQL_POTENTIAL_TAG_PROMPT_VERSION,
                    "category": "adf-sql-assessment-category-v4-usd-only",
                    "bundling": DISTRIBUTION_BUNDLING_VERSION if self.adf_context
                        and self.adf_context.get("distributionBundling") else None,
                },
            )
        return payload


def _read_pinned(
    uri: str, expected_sha256: str, read: Callable[[str], bytes],
) -> bytes:
    if len(expected_sha256) != 64 or any(char not in "0123456789abcdef" for char in expected_sha256):
        raise ValueError("Reference SHA-256 must contain exactly 64 lowercase hexadecimal characters.")
    data = read(uri)
    if hashlib.sha256(data).hexdigest() != expected_sha256:
        raise ValueError(f"Reference bytes changed; review and pin the approved snapshot: {uri}")
    return data


def _with_reference_reviews(
    result: DemoWorkflowResult, packages: Sequence[NormalizedInvoicePackage],
    exceptions: Sequence[Mapping[str, object]], master: TaskMasterSnapshot,
    request: DemoWorkflowRequest, policy: DemoPolicySnapshot,
    asset_master: AssetClassMaster,
) -> DemoWorkflowResult:
    tasks = list(result.task_determinations)
    assessments = list(result.assessments)
    summaries = list(result.packages)
    reasons_by_package: dict[str, list[str]] = {}
    for item in exceptions:
        reasons = item["reasons"]
        if not isinstance(reasons, list) or not all(isinstance(reason, str) for reason in reasons):
            raise ValueError("Reference exception reasons must be a list of strings.")
        reasons_by_package[str(item["packageId"])] = reasons
    for package in packages:
        if package.package_id not in reasons_by_package:
            continue
        reasons = reasons_by_package[package.package_id]
        reason = " ".join(reasons)
        nuvolo = package.nuvolo_context
        for line in package.lines:
            tasks.append(TaskDetermination(
                workflow_run_id=request.workflow_run_id, package_id=package.package_id,
                invoice_id=package.invoice_id, line_id=line.line_id,
                classification_type="ASSET_CLASS" if is_eu_invoice(package) else "TASK",
                resolution_status=TaskResolutionStatus.REVIEW, match_method=TaskMatchMethod.REVIEW, confidence=0,
                unresolved_reason=reason, rationale=reason,
                evidence_refs=[f"source:{package.source.sha256}", f"line:{line.line_id}"],
                task_master_sha256=canonical_sha256(asset_master.model_dump(mode="json", by_alias=True))
                    if is_eu_invoice(package) else master.source.sha256.lower(),
                task_master_version=asset_master.source_sha256 if is_eu_invoice(package) else master.snapshot_id,
                model_deployment=None,
                prompt_version="adf-reference-review-v1", created_at_utc=result.completed_at_utc,
            ))
            assessments.append(CapitalizationAssessment(
                workflow_run_id=request.workflow_run_id, package_id=package.package_id,
                invoice_id=package.invoice_id, line_id=line.line_id,
                nature_result=NatureResult.REVIEW, repair_maintenance_indicator=False,
                nuvolo_risk_flag=nuvolo.risk_flag, nuvolo_review_reasons=nuvolo.review_reasons,
                never_capitalize_hit=False, recommendation=CapitalizationRecommendation.REVIEW,
                outcome_category="REFERENCE_OR_EXTRACTION_REVIEW",
                bundling_disposition=BundlingDisposition.REVIEW, missing_inputs=reasons, review_reasons=reasons,
                rationale=reason, used_llm=False, model_version=None,
                policy_version=policy.policy_id, created_at_utc=result.completed_at_utc,
            ))
        summaries.append(WorkflowPackageSummary(
            package_id=package.package_id, invoice_id=package.invoice_id,
            line_count=len(package.lines), resolved_task_count=0,
            review_task_count=0 if is_eu_invoice(package) else len(package.lines),
            review_asset_class_count=len(package.lines) if is_eu_invoice(package) else 0,
            capex_count=0, opex_count=0, review_assessment_count=len(package.lines),
        ))
    return DemoWorkflowResult.model_validate({
        **result.model_dump(mode="python"),
        "task_determinations": tasks, "assessments": assessments, "packages": summaries,
    })


def run_adf_batch(
    *,
    input_base_uri: str,
    output_base_uri: str,
    workflow_run_id: str,
    task_master_uri: str,
    task_master_sha256: str,
    policy_uri: str,
    policy_sha256: str,
    provider: ModelProvider,
    regional_inputs: bool = False,
    html_output_base_uri: Optional[str] = None,
    connection: Optional[DatabaseConnection] = None,
    fresh_pdf_extraction: bool = False,
    allow_provisional_pdf_recommendations: bool = False,
    demo_recommendations: bool = False,
    governed_sql_references: bool = False,
    distribution_bundling: bool = False,
    translator: Optional[DescriptionTranslator] = None,
    read: Callable[[str], bytes] = read_source,
    write: Callable[[str, object], None] = _write_artifact,
    write_html: Callable[[str, str], None] = write_review_html,
) -> dict[str, object]:
    if html_output_base_uri is not None:
        _validate_base(html_output_base_uri)
    if governed_sql_references and connection is None:
        raise ValueError("Governed SQL references require --sql-persist and an Azure SQL connection.")
    if distribution_bundling and not governed_sql_references:
        raise ValueError("Distribution bundling requires governed SQL references and persistence.")
    if allow_provisional_pdf_recommendations and not fresh_pdf_extraction:
        raise ValueError("Provisional PDF recommendations require fresh PDF extraction.")
    if demo_recommendations and not (fresh_pdf_extraction and allow_provisional_pdf_recommendations):
        raise ValueError("Demo recommendations require fresh extraction and provisional-demo PDF mode.")
    master_bytes = _read_pinned(task_master_uri, task_master_sha256, read)
    policy_bytes = _read_pinned(policy_uri, policy_sha256, read)
    master = TaskMasterSnapshot.model_validate_json(master_bytes)
    asset_master = load_asset_class_master()
    policy = DemoPolicySnapshot.model_validate_json(policy_bytes)
    if policy.region != "NORTH_AMERICA":
        raise ValueError("This intake worker requires a North American policy snapshot.")
    if connection is not None:
        from .demo_v2_adf_sql import load_adf_asset_class_master, load_adf_task_master

        master = load_adf_task_master(connection, master)
        asset_master = load_adf_asset_class_master(connection, asset_master)
    references = load_sql_policy_references(connection) \
        if governed_sql_references and connection is not None else None
    distributions = []
    if distribution_bundling:
        if references is None or connection is None:
            raise ValueError("Distribution bundling requires SQL policy and allocation references.")
        if not any(row.category_code == "CAPEX_POTENTIAL_BUNDLING" and row.enabled_for_demo
                   for row in references.outcome_categories):
            raise ValueError("Apply reviewed migration 022 to enable the potential-bundling review category.")
        distributions = load_po_distributions(connection)
    policies = {policy.capitalization.currency: policy}
    if demo_recommendations and references is None:
        for currency, amount in {"USD": 1000, "EUR": 1000, "DKK": 7500}.items():
            payload = policy.model_dump(mode="json", by_alias=True)
            payload["capitalization"].update(currency=currency, baseThreshold=amount)
            for setting in payload["settings"]:
                setting.update(
                    status="PROPOSED_DEMO_ASSUMPTION",
                    evidence="Explicit conditional ADF demo; native currency, no FX; not approved regional policy.",
                )
                if setting["settingId"] == "base-threshold":
                    setting["value"] = {"amount": amount, "currency": currency}
            policies[currency] = DemoPolicySnapshot.model_validate(payload)
    if fresh_pdf_extraction and not provider.supports_vision():
        raise ValueError("Fresh ADF PDF extraction requires a vision-capable provider.")
    artifacts: dict[str, object] = {}
    source_bytes: dict[str, bytes] = {}

    def pinned_read(uri: str) -> bytes:
        if uri not in source_bytes:
            source_bytes[uri] = read(uri)
        return source_bytes[uri]

    def retain(uri: str, document: object) -> None:
        write(uri, document)
        artifacts[uri] = document

    intake = prepare_intake(
        input_base_uri=input_base_uri, output_base_uri=output_base_uri,
        workflow_run_id=workflow_run_id, policy_version=policy.policy_id,
        regional_inputs=regional_inputs,
        read=pinned_read, write=retain,
    )
    request = DemoWorkflowRequest.model_validate(artifacts[intake.request_uri])
    packages = [
        _package_from_payload(artifacts[reference.package_uri], package_id=reference.package_id)
        for reference in request.packages
    ]
    if references is not None:
        policies = {}
        for package in packages:
            if not package.source.file_name.lower().endswith((".zip", ".xlsx")):
                raise ValueError("SQL-governed demo routing requires original ZIP or XLSX source provenance.")
            threshold, _ = references.threshold_for(
                package, request.requested_at_utc.date(), allow_demo=demo_recommendations,
            )
            if threshold is None or threshold.threshold_type == "USD_BUDGET_EXPENDITURE":
                continue
            native = policy.model_dump(mode="json", by_alias=True)
            native["region"] = "EUROPE" if is_eu_invoice(package) else "NORTH_AMERICA"
            native["capitalization"].update(
                currency=threshold.currency, baseThreshold=float(threshold.governed_threshold),
            )
            for setting in native["settings"]:
                if setting["settingId"] == "base-threshold":
                    setting["evidence"] = f"{threshold.citation}; {threshold.policy_reference}"
                    setting["value"] = {"amount": float(threshold.governed_threshold), "currency": threshold.currency}
            selected = DemoPolicySnapshot.model_validate(native)
            if threshold.currency in policies and policies[threshold.currency] != selected:
                raise ValueError("Conflicting regional policy snapshots cannot share one currency handoff.")
            policies[threshold.currency] = selected
    run_uri = _join(output_base_uri, workflow_run_id)
    if references is not None:
        write(_join(run_uri, "sql-reference-snapshot.json"), {
            "sha256": references.sha256, "policyAsOfDate": request.requested_at_utc.date().isoformat(),
            "policyDateBasis": "DEMO_RUN_DATE_NOT_HISTORICAL_BOOKING_APPROVAL",
            "references": references.model_dump(mode="json", by_alias=True),
        })
    if distribution_bundling:
        write(_join(run_uri, "po-distribution-snapshot.json"), {
            "sha256": canonical_sha256([row.model_dump(mode="json", by_alias=True) for row in distributions]),
            "purpose": "PO_REFERENCE_NOT_CONFIRMED_INVOICE_CODING",
            "rows": [row.model_dump(mode="json", by_alias=True) for row in distributions],
        })
    extraction_documents: dict[str, dict] = {}
    extraction_calls: list[dict] = []
    if fresh_pdf_extraction:
        from .demo_v2_adf_extraction import extract_adf_pdfs

        extracted = extract_adf_pdfs(
            packages=packages, intake=intake, provider=provider, run_uri=run_uri,
            read=pinned_read, write=write,
            allow_provisional_recommendations=allow_provisional_pdf_recommendations,
            corroborate_archive_currency=demo_recommendations,
        )
        packages = extracted.packages
        extraction_documents = extracted.documents
        extraction_calls = extracted.calls
        for package in packages:
            write(_join(run_uri, "processing-packages", f"{package.package_id}.json"),
                  package.model_dump(mode="json", by_alias=True))
        request = request.model_copy(update={"packages": [
            reference.model_copy(update={
                "package_uri": _join(run_uri, "processing-packages", f"{reference.package_id}.json"),
            }) for reference in request.packages
        ]})
    translation_uri = None
    if translator is not None:
        translation_uri = _join(run_uri, "translation.json")
        try:
            translated_packages = translate_invoice_packages(packages, translator)
        except (ValueError, OSError) as exc:
            write(translation_uri, {
                "workflowRunId": workflow_run_id, "status": "FAILED",
                "stage": "TRANSLATION", "scope": "BATCH",
                "packageIds": [package.package_id for package in packages], "error": str(exc),
            })
            raise
        for translated in translated_packages:
            write(_join(run_uri, "translated-packages", f"{translated.package_id}.json"),
                  translated.model_dump(mode="json", by_alias=True))
        packages = translated_packages
        request = request.model_copy(update={"packages": [
            reference.model_copy(update={
                "package_uri": _join(run_uri, "translated-packages", f"{reference.package_id}.json"),
            }) for reference in request.packages
        ]})
        descriptions = [line.description for package in packages for line in package.lines]
        unique_descriptions = set(descriptions)
        write(translation_uri, {
            "workflowRunId": workflow_run_id, "status": "SUCCEEDED",
            "stage": "TRANSLATION", "engine": "AZURE_TRANSLATOR_NMT",
            "apiVersion": "2026-06-06", "targetLanguage": "en",
            "lineCount": len(descriptions), "uniqueDescriptionCount": len(unique_descriptions),
            "reusedTranslationLineCount": len(descriptions) - len(unique_descriptions),
            "sourceTextUtf16Units": sum(len(text.encode("utf-16-le")) // 2 for text in descriptions),
            "submittedTextUtf16Units": sum(len(text.encode("utf-16-le")) // 2 for text in unique_descriptions),
            "sourceDescriptionsPreserved": True,
            "completedAtUtc": datetime.now(timezone.utc).isoformat(),
            "packages": [{"packageId": package.package_id, "packageUri": reference.package_uri}
                         for package, reference in zip(packages, request.packages)],
        })
    reference_exceptions: list[dict[str, object]] = []
    canadian_catalogs = None
    if references is not None and connection is not None and any(is_canadian_invoice(package) for package in packages):
        from .demo_v2_adf_sql import load_adf_canadian_task_masters

        canadian_catalogs = load_adf_canadian_task_masters(connection)
        write(_join(run_uri, "canadian-task-master-snapshot.json"), {
            catalog: snapshot.model_dump(mode="json", by_alias=True)
            for catalog, snapshot in canadian_catalogs.items()
        })
    model_packages = []
    package_uris = {reference.package_id: reference.package_uri for reference in request.packages}
    for package in packages:
        reasons = []
        if is_canadian_invoice(package) and canadian_catalogs is None:
            reasons.append(
                "Canadian invoice requires its governed MACS or CTI TaskMaster catalog. "
                "Canadian SQL-governed catalog routing is unavailable; US TaskMaster and EU asset-class fallback are prohibited."
            )
        if package.package_id in extraction_documents:
            reasons.extend(extraction_documents[package.package_id]["blockingReviewReasons"])
        if references is None and not is_eu_invoice(package) and not demo_recommendations and (master.region_code != "US" or package.country_region not in {
            "US", "USA", "United States", "North America",
        }):
            reasons.append("No governed regional TaskMaster snapshot is supplied for this invoice.")
        if references is None and package.currency not in policies:
            reasons.append("No governed native-currency policy is supplied; no FX conversion is authorized.")
        if reasons:
            reference_exceptions.append({
                "packageId": package.package_id, "invoiceId": package.invoice_id,
                "packageUri": package_uris[package.package_id],
                "sourceSha256": package.source.sha256,
                "lineIds": [line.line_id for line in package.lines],
                "currency": package.currency, "countryRegion": package.country_region,
                "route": "REVIEW_REQUIRED", "reasons": reasons, "modelCalls": 0,
                "normalizationReviewReasons": package.data_quality.review_reasons,
            })
        else:
            model_packages.append(package)
    exceptions_uri = _join(run_uri, "reference-exceptions.json")
    write(exceptions_uri, {
        "workflowRunId": workflow_run_id, "packages": reference_exceptions,
        "businessApproved": False,
    })
    if not model_packages and not (fresh_pdf_extraction or regional_inputs or html_output_base_uri is not None):
        raise ValueError("No invoice has matching regional TaskMaster and native-currency policy references.")
    model_ids = {package.package_id for package in model_packages}
    full_request = request
    model_request = request.model_copy(update={
        "packages": [reference for reference in request.packages if reference.package_id in model_ids],
    }) if model_packages else None
    if model_request is not None and demo_recommendations:
        model_request = model_request.model_copy(update={"allow_synthetic_inputs": True})
    model_request_uri = _join(run_uri, "model-request.json")
    write(model_request_uri, model_request.model_dump(mode="json", by_alias=True) if model_request else {
        "workflowRunId": workflow_run_id, "packages": [], "route": "ALL_SOURCES_REQUIRE_REVIEW",
    })
    input_hash = canonical_sha256({
        "intake": intake.model_dump(mode="json", by_alias=True),
        "taskMasterSha256": task_master_sha256, "policySha256": policy_sha256,
        "sqlTaskMasterSha256": canonical_sha256(master.model_dump(mode="json", by_alias=True)) if connection else None,
        "canadianTaskMasterSha256": canonical_sha256({
            catalog: snapshot.model_dump(mode="json", by_alias=True)
            for catalog, snapshot in canadian_catalogs.items()
        }) if canadian_catalogs else None,
        "assetClassMasterSha256": canonical_sha256(asset_master.model_dump(mode="json", by_alias=True)),
        "freshPdfExtraction": fresh_pdf_extraction,
        "demoRecommendations": demo_recommendations,
        "sqlPolicyReferencesSha256": references.sha256 if references else None,
        "currencyPolicies": {key: value.model_dump(mode="json", by_alias=True) for key, value in policies.items()},
        "processingPackages": [package.model_dump(mode="json", by_alias=True) for package in packages],
        "distributionBundling": distribution_bundling,
        "poDistributionSnapshotSha256": canonical_sha256([
            row.model_dump(mode="json", by_alias=True) for row in distributions
        ]) if distribution_bundling else None,
    })
    workflow = AdfDecisionWorkflow(
        sources=model_packages, provider=provider, deployment=request.model_deployment,
        task_master=master, fixture_id=workflow_run_id, input_sha256=input_hash,
        demo_recommendations=demo_recommendations,
        asset_class_master=asset_master,
    )
    workflow.governed_references = references
    workflow.canadian_catalogs = canadian_catalogs
    evidence_uri = _join(run_uri, "llm-evidence.json")
    result_uri = _join(run_uri, "result.json")
    workflow.adf_context = {
        "inputSha256": input_hash, "taskMasterSha256": task_master_sha256,
        "taskMasterSnapshotSha256": canonical_sha256(master.model_dump(mode="json", by_alias=True)),
        "canadianTaskCatalogs": {
            catalog: {
                "source": snapshot.source.model_dump(mode="json", by_alias=True),
                "activeTaskCount": snapshot.active_task_count,
                "snapshotSha256": canonical_sha256(snapshot.model_dump(mode="json", by_alias=True)),
            } for catalog, snapshot in (canadian_catalogs or {}).items()
        },
        "policySha256": policy_sha256, "policyApprovalStatus": policy.approval_status,
        "sourceManifestUri": _join(run_uri, "intake.json"),
        "modelRequestUri": model_request_uri, "referenceExceptionsUri": exceptions_uri,
        "freshPdfExtraction": fresh_pdf_extraction, "extractionCalls": extraction_calls,
        "translationUri": translation_uri,
        "allowProvisionalPdfRecommendations": allow_provisional_pdf_recommendations,
        "demoRecommendations": demo_recommendations,
        "demoAssumptions": {
            "nativeThresholds": {key: value.capitalization.base_threshold for key, value in policies.items()},
            "fxConversion": False, "businessApproved": False,
            "crossRegionUsCatalog": False,
            "missingUnitCostBasis": "CONDITIONAL_LINE_AMOUNT_PROXY" if demo_recommendations else "REVIEW",
            "sourceValuesOverwritten": False,
        },
        "currencyPolicies": {key: value.model_dump(mode="json", by_alias=True) for key, value in policies.items()},
        "provisionalPackageIds": [
            package_id for package_id, document in extraction_documents.items()
            if document["provisionalRecommendations"]
        ],
        "extractionCallsAttempted": len(extraction_calls),
        "taskMasterSource": "pub.v1_TaskMaster" if connection is not None else "PINNED_JSON",
        "assetClassMasterSource": "ref.assetClassMaster" if connection is not None else "PINNED_JSON",
        "assetClassMasterSha256": canonical_sha256(asset_master.model_dump(mode="json", by_alias=True)),
        "assetClassSourceWorkbookSha256": asset_master.source_sha256,
        "classificationRouting": (
            "REGIONAL_INPUT_FOLDER_WITH_COUNTRY_VALIDATION;CA_CATALOG_REVIEW"
            if regional_inputs else "SOURCE_ZIP_NA_TASKMASTER;SOURCE_XLSX_EU_ASSETCLASSMASTER"
        ),
        "governedSqlReferences": references is not None,
        "sqlPolicyReferencesSha256": references.sha256 if references else None,
        "sqlReferenceSnapshotUri": _join(run_uri, "sql-reference-snapshot.json") if references else None,
        "bundlingDeferred": references is not None and not distribution_bundling,
        "distributionBundling": distribution_bundling,
        "poDistributionSnapshotUri": _join(run_uri, "po-distribution-snapshot.json") if distribution_bundling else None,
    }
    if references is not None:
        workflow.adf_context["demoAssumptions"] = {
            "nativeThresholds": {},
            "thresholdAuthority": "SQL_REFERENCE_ROWS_WITH_ORIGINAL_APPROVAL_LABELS",
            "policyDateBasis": "DEMO_RUN_DATE_NOT_HISTORICAL_BOOKING_APPROVAL",
            "fxConversion": True, "businessApproved": False, "crossRegionUsCatalog": False,
            "fxConversionMeaning": "BUDGET_CONVERSION_ENABLED_NOT_GUARANTEED_FOR_EVERY_LINE",
            "fxRateBasis": "APPROVED_EFFECTIVE_BUDGET_RATE_OR_REVIEW",
            "assessmentBasis": "INVOICE_LINE_USD",
            "assessmentBasisAuthority": "USER_CONFIRMED_INDEPENDENT_INVOICE_LINE",
            "projectExceptionStatus": "NOT_EVALUATED_NO_AUTHORITATIVE_SITE_PROJECT_CONTEXT",
            "missingUnitCostBasis": "NOT_REQUIRED_FOR_INVOICE_LINE_BASIS",
            "sourceValuesOverwritten": False,
        }

    def persist_evidence(document: dict[str, object]) -> None:
        document.update(workflow.adf_context or {})
        document["provenance"] = f"ORIGINAL_SOURCE_DEMO_WITH_UNAPPROVED_POLICY:{workflow_run_id}"
        write(evidence_uri, document)

    result: Optional[DemoWorkflowResult] = None
    model_result: Optional[DemoWorkflowResult] = None
    try:
        if model_request is not None:
            model_result = run_demo_v2_workflow(
                request=model_request, packages=model_packages, task_master=master, policy=policy,
                task_resolver=workflow.resolve, assessment_resolver=workflow.assess,
                bundle_resolver=workflow.bundle,
                currency_policies=policies if demo_recommendations and references is None else None,
                enable_bundling=references is None,
            )
            result = model_result
            workflow.finish(model_result)
    except (ModelError, ValueError, OSError) as exc:
        workflow.error = f"{type(exc).__name__}: {exc}"
        if result is not None:
            evidence = workflow.evidence(result)
        else:
            evidence = {
                "workflowRunId": workflow_run_id, "status": "INCOMPLETE",
                "error": workflow.error,
                "calls": [call.model_dump(mode="json", by_alias=True) for call in workflow.calls],
            }
        persist_evidence(evidence)
        if result is not None:
            write(result_uri, result.model_dump(mode="json", by_alias=True))
        raise
    if model_result is None:
        result = DemoWorkflowResult(
            workflow_run_id=workflow_run_id, status=WorkflowExecutionStatus.SUCCEEDED,
            started_at_utc=request.requested_at_utc, completed_at_utc=datetime.now(timezone.utc),
            packages=[], task_determinations=[], assessments=[],
        )
    assert result is not None
    # Keep the JSON-only default's original model-subset contract.
    if connection is not None or fresh_pdf_extraction or regional_inputs or html_output_base_uri is not None:
        result = _with_reference_reviews(result, packages, reference_exceptions, master, full_request, policy, asset_master)
    if references is not None:
        conversions = {
            (package.package_id, line.line_id): convert_line_to_usd(
                package, line, references, full_request.requested_at_utc.date(),
            ) for package in packages for line in package.lines
        }
        for assessment in result.assessments:
            expected = conversions[(assessment.package_id, assessment.line_id)]
            if assessment.currency_conversion is not None and assessment.currency_conversion != expected:
                raise ValueError("Assessment conversion evidence differs from the original source and budget rates.")
        result = result.model_copy(update={"assessments": [
            assessment.model_copy(update={"currency_conversion": conversions[(assessment.package_id, assessment.line_id)]})
            for assessment in result.assessments
        ]})
    tagged_packages = [package for package in packages
                       if package.package_id in {item.package_id for item in result.task_determinations}]
    tag_provider = _AuditedProvider(
        provider, workflow.calls, deployment=request.model_deployment, stage="POTENTIAL_TAGS",
    )
    try:
        result = screen_potential_tags(tagged_packages, result, tag_provider, sql_references=references)
        if distribution_bundling:
            result = evaluate_distribution_bundling(packages, result, distributions)
        if references is not None:
            result = suggest_assessment_categories(
                tagged_packages, result, references, _AuditedProvider(
                    provider, workflow.calls, deployment=request.model_deployment, stage="ASSESSMENT_CATEGORY",
                ),
            )
    except (ModelError, ValueError, OSError) as exc:
        workflow.error = f"Potential screening/category suggestion failed: {type(exc).__name__}: {exc}"
        workflow.complete = False
        if isinstance(exc, ValueError) and workflow.calls \
                and workflow.calls[-1].stage in {"POTENTIAL_TAGS", "ASSESSMENT_CATEGORY"}:
            workflow.calls[-1].validation_error = str(exc)
        persist_evidence(workflow.evidence(result))
        raise
    if model_result is not None:
        model_result = model_result.model_copy(update={"task_determinations": [
            item for item in result.task_determinations if item.package_id in model_ids
        ], "assessments": [item for item in result.assessments if item.package_id in model_ids],
            "bundle_groups": result.bundle_groups})
    if connection is not None:
        # These candidate counts become authoritative only after SQL readback and batch.json.
        result = result.model_copy(update={"persistence": PersistenceCounts(
            task_suggestions=sum(item.classification_type == "TASK" for item in result.task_determinations),
            asset_class_suggestions=sum(item.classification_type == "ASSET_CLASS" for item in result.task_determinations),
            assessments=len(result.assessments),
            bundle_groups=len(result.bundle_groups),
            bundle_members=sum(len(group.members) for group in result.bundle_groups),
        )})
    assert workflow.adf_context is not None
    workflow.adf_context["potentialReviewTags"] = {
        "promptVersion": SQL_POTENTIAL_TAG_PROMPT_VERSION if references else POTENTIAL_TAG_PROMPT_VERSION,
        "approvalStatus": "POTENTIAL_REVIEW_ONLY",
        "screenedLineCount": sum(item.potential_tags is not None for item in result.task_determinations),
        "changesAccountingOrBundlingDecisions": False, "calculatesAroLiability": False,
        "bundlingKeywordSignalsEnabled": True, "bundlingSignalsAreNotCandidateGroups": True,
    }
    workflow.adf_context["completeResultSha256"] = canonical_sha256(
        result.model_dump(mode="json", by_alias=True),
    )
    evidence = workflow.evidence(model_result or result)
    if model_result is None:
        evidence["status"] = "TAG_SCREENING_ONLY_REFERENCE_REVIEW"
    persist_evidence(evidence)
    write(result_uri, result.model_dump(mode="json", by_alias=True))
    sql_counts: dict[str, int] = {}
    review_uri = None
    if connection is not None:
        from .demo_v2_adf_review import build_adf_review
        from .demo_v2_adf_sql import persist_adf_results

        review = build_adf_review(
            intake=intake, packages=packages, result=result, evidence=evidence,
            master=master, policy=policy, exceptions=reference_exceptions,
            extraction_documents=extraction_documents,
            policies=policies,
            asset_class_codes=[item.asset_class_code for item in asset_master.classes],
            canadian_catalogs=canadian_catalogs,
        )
        review_uri = _join(run_uri, "review.json")
        write(review_uri, review)
        try:
            if references is not None and load_sql_policy_references(connection).sha256 != references.sha256:
                raise ValueError("SQL policy references changed during inference; no results were committed.")
            if distribution_bundling and load_po_distributions(connection) != distributions:
                raise ValueError("PO distribution reference changed during inference; no results were committed.")
            if canadian_catalogs is not None:
                from .demo_v2_adf_sql import load_adf_canadian_task_masters

                if load_adf_canadian_task_masters(connection) != canadian_catalogs:
                    raise ValueError("Canadian TaskMaster changed during inference; no results were committed.")
            sql_counts = persist_adf_results(
                connection, request=full_request, packages=packages, result=result,
                model_result=model_result, workflow=workflow if model_result else None,
                review=review, read=pinned_read,
            )
        except Exception as exc:
            write(_join(run_uri, "sql-failure.json"), {
                "workflowRunId": workflow_run_id, "status": "FAILED",
                "error": f"{type(exc).__name__}: {exc}", "completionPublished": False,
            })
            raise
    summary: dict[str, object] = {
        "schemaVersion": "1.0-capex-adf-batch",
        "demoRecommendations": demo_recommendations,
        "governedSqlReferences": references is not None,
        "sqlPolicyReferencesSha256": references.sha256 if references else None,
        "bundlingDeferred": references is not None and not distribution_bundling,
        "distributionBundling": distribution_bundling,
        "distributionReviewLineCount": sum(
            item.po_distribution_review is not None and item.bundling_disposition == BundlingDisposition.REVIEW
            for item in result.assessments
        ),
        "categorySuggestionCount": sum(item.category_suggestion is not None for item in result.assessments),
        "resolvedTaskCount": sum(task.classification_type == "TASK" and
            task.resolution_status == TaskResolutionStatus.RESOLVED for task in result.task_determinations),
        "resolvedAssetClassCount": sum(task.classification_type == "ASSET_CLASS" and
            task.resolution_status == TaskResolutionStatus.RESOLVED for task in result.task_determinations),
        "capexCount": sum(item.recommendation == CapitalizationRecommendation.CAPEX for item in result.assessments),
        "opexCount": sum(item.recommendation == CapitalizationRecommendation.OPEX for item in result.assessments),
        "stage": "MODEL_WORKFLOW_COMPLETED" if model_result is not None else "REFERENCE_REVIEW_COMPLETED",
        "workflowRunId": workflow_run_id,
        "regionalInputs": regional_inputs,
        "status": "REVIEW_REQUIRED" if reference_exceptions or any(
            document["provisionalRecommendations"] for document in extraction_documents.values()
        ) or any(
            item.recommendation.value == "REVIEW" for item in result.assessments
        ) or any(
            item.resolution_status.value == "REVIEW" for item in result.task_determinations
        ) or any(
            item.bundling_disposition == BundlingDisposition.REVIEW for item in result.assessments
        ) or (
            workflow.bundle_decisions is not None
            and any(item.decision == "REVIEW" for item in workflow.bundle_decisions.items)
        ) else "RECOMMENDATIONS_READY",
        "sourceFormat": "ORIGINAL_PDF_AND_JC_LEDGER" if fresh_pdf_extraction else "ABBYY_CSV_AND_JC_LEDGER",
        "freshPdfExtraction": fresh_pdf_extraction,
        "allowProvisionalPdfRecommendations": allow_provisional_pdf_recommendations,
        "provisionalPackageCount": sum(
            bool(document["provisionalRecommendations"]) for document in extraction_documents.values()
        ),
        "inputSha256": input_hash,
        "taskMasterSha256": task_master_sha256,
        "taskMasterSnapshotSha256": workflow.adf_context["taskMasterSnapshotSha256"],
        "policySha256": policy_sha256,
        "policyApprovalStatus": policy.approval_status,
        "sourceCount": len(intake.sources),
        "packageCount": intake.package_count,
        "lineCount": sum(len(package.lines) for package in packages),
        "preprocessedLineCount": intake.line_count,
        "excludedRecordCount": intake.excluded_record_count,
        "modelPackageCount": len(model_packages),
        "referenceExceptionPackageCount": len(reference_exceptions),
        "referenceExceptionLineCount": sum(
            len(package.lines) for package in packages if package.package_id not in model_ids
        ),
        "taskSuggestionCount": sum(item.classification_type == "TASK" for item in result.task_determinations),
        "assetClassSuggestionCount": sum(item.classification_type == "ASSET_CLASS" for item in result.task_determinations),
        "potentialTagScreenedLineCount": sum(item.potential_tags is not None for item in result.task_determinations),
        "potentialBundlingKeywordLineCount": sum(
            any(tag.tag == "POTENTIAL_BUNDLING" for tag in item.potential_tags or [])
            for item in result.task_determinations
        ),
        "potentialAroLineCount": sum(any(tag.tag == "POTENTIAL_ARO" for tag in item.potential_tags or [])
                                   for item in result.task_determinations),
        "assessmentCount": len(result.assessments),
        "bundleDecisionCount": len(workflow.bundle_decisions.items) if workflow.bundle_decisions else 0,
        "bundleGroupCount": len(result.bundle_groups),
        "modelCallsAttempted": len(workflow.calls) + len(extraction_calls),
        "modelResponsesReceived": sum(call.response is not None for call in workflow.calls) + len(extraction_calls),
        "taskMasterSource": "pub.v1_TaskMaster" if connection else "PINNED_JSON",
        "sqlPersistence": sql_counts, "reviewUri": review_uri,
        "reviewStatus": "AWAITING_ANALYST" if connection else "NOT_IMPORTED",
        "resultUri": result_uri, "evidenceUri": evidence_uri, "referenceExceptionsUri": exceptions_uri,
        "intakeUri": _join(run_uri, "intake.json"),
        "translationUri": translation_uri,
        "requestUri": intake.request_uri, "modelRequestUri": model_request_uri,
        "completedAtUtc": datetime.now(timezone.utc).isoformat(),
        "persistence": "AZURE_SQL_AND_IMMUTABLE_JSON" if connection else "IMMUTABLE_JSON_ARTIFACTS",
        "sqlWrites": sum(sql_counts.values()), "humanApproval": False, "erpWrites": 0,
    }
    if html_output_base_uri is not None:
        html_uri = _join(html_output_base_uri, workflow_run_id, "review.html")
        try:
            snapshot = build_review_snapshot(
                intake, packages, result=result,
                bundling_status="RECORDED" if distribution_bundling else "DEFERRED" if references is not None else (
                    "RECORDED" if workflow.bundle_decisions is not None else "NOT_EVALUATED"
                ),
                bundling_evaluated_package_ids=[
                    package.package_id for package in model_packages
                ] if workflow.bundle_decisions is not None else [
                    package.package_id for package in packages
                    if any(
                        item.package_id == package.package_id
                        and item.po_distribution_review is not None
                        and item.po_distribution_review.status != "NOT_APPLICABLE"
                        for item in result.assessments
                    )
                ] if distribution_bundling else [],
                category_guidance={
                    item.category_code: {
                        "reviewConsiderations": item.review_considerations,
                        "suggestedAction": item.suggested_action,
                    } for item in references.outcome_categories
                } if references is not None else None,
            )
            html = render_review_visual(snapshot)
            write_html(html_uri, html)
        except Exception as exc:
            write(_join(run_uri, "html-failure.json"), {
                "workflowRunId": workflow_run_id, "stage": "HTML_REVIEW", "status": "FAILED",
                "error": f"{type(exc).__name__}: {exc}", "completionPublished": False,
                "sqlPersistenceAlreadyCommitted": connection is not None,
                "htmlReviewUri": html_uri,
            })
            raise
        summary.update(
            htmlReviewUri=html_uri,
            htmlReviewSha256=hashlib.sha256(html.encode("utf-8")).hexdigest(),
            htmlSnapshotSha256=snapshot["snapshotSha256"],
        )
    write(_join(run_uri, "batch.json"), summary)
    return summary


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-base-uri", required=True)
    parser.add_argument("--regional-inputs", action="store_true",
                        help="Discover invoices in eur and na beneath the input base URI.")
    parser.add_argument("--output-base-uri", required=True)
    parser.add_argument("--html-output-base-uri",
                        help="Publish <run-id>/review.html after successful processing/persistence, before batch.json.")
    parser.add_argument("--workflow-run-id", required=True)
    parser.add_argument("--task-master-uri", required=True)
    parser.add_argument("--task-master-sha256", required=True)
    parser.add_argument("--policy-uri", required=True)
    parser.add_argument("--policy-sha256", required=True)
    parser.add_argument("--execute", action="store_true", required=True,
                        help="Explicitly opt in to billable model calls.")
    parser.add_argument("--sql-persist", action="store_true",
                        help="Read SQL TaskMaster and atomically persist results plus analyst-review handoff.")
    parser.add_argument("--governed-sql-references", action="store_true",
                        help="Use SQL policy/indicator/category tables; honor their basis and defer bundling.")
    parser.add_argument("--distribution-bundling", action="store_true",
                        help="Opt in to exact PO-distribution current-run candidates after SQL handoff 022.")
    parser.add_argument("--fresh-pdf-extraction", action="store_true",
                        help="Extract original PDF members with vision, rather than using ABBYY CSV facts.")
    parser.add_argument("--translate-line-items", action="store_true",
                        help="Opt in to billable Azure NMT translation of existing descriptions before classification.")
    parser.add_argument("--pdf-recommendation-mode", choices=("strict", "provisional-demo"), default="strict",
                        help="Demo-only opt-in for reliable line evidence with incomplete details; analyst review remains required.")
    parser.add_argument("--recommendation-mode", choices=("strict", "conditional-demo"), default="strict",
                        help="Unapproved native-currency policies, semantic catalog lookup and conditional expenditure advice.")
    args = parser.parse_args(argv)
    if args.pdf_recommendation_mode == "provisional-demo" and not args.fresh_pdf_extraction:
        parser.error("provisional-demo requires --fresh-pdf-extraction")
    if args.governed_sql_references and not args.sql_persist:
        parser.error("--governed-sql-references requires --sql-persist")
    if args.distribution_bundling and not args.governed_sql_references:
        parser.error("--distribution-bundling requires --governed-sql-references")
    from ..intelligence.azure_openai import AzureOpenAIProvider
    from ..resilience import make_resilient

    provider = make_resilient(AzureOpenAIProvider(
        deployment="gpt-5.1", endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
        managed_identity_client_id=os.environ["AZURE_CLIENT_ID"], json_mode=True,
    ), run_id=args.workflow_run_id)
    connection = None
    translator = None
    credential = None
    try:
        if args.translate_line_items:
            token_provider = None
            api_key = os.environ.get("CAPEX_TRANSLATOR_KEY")
            if not api_key:
                from azure.identity import DefaultAzureCredential, get_bearer_token_provider

                credential = DefaultAzureCredential(
                    managed_identity_client_id=os.environ.get("AZURE_CLIENT_ID"),
                )
                token_provider = get_bearer_token_provider(
                    credential, "https://cognitiveservices.azure.com/.default",
                )
            translator = AzureNmtTranslator(
                endpoint=os.environ["CAPEX_TRANSLATOR_ENDPOINT"],
                region=os.environ["CAPEX_TRANSLATOR_REGION"],
                api_key=api_key, token_provider=token_provider,
            )
        if args.sql_persist:
            from .sql_connection import connect_azure_sql

            connection = connect_azure_sql(
                server_fqdn=os.environ["CAPEX_SQL_SERVER"], database_name=os.environ["CAPEX_SQL_DATABASE"],
                managed_identity_client_id=os.environ["AZURE_CLIENT_ID"],
            )
        summary = run_adf_batch(
            input_base_uri=args.input_base_uri, output_base_uri=args.output_base_uri,
            regional_inputs=args.regional_inputs,
            html_output_base_uri=args.html_output_base_uri,
            workflow_run_id=args.workflow_run_id, task_master_uri=args.task_master_uri,
            task_master_sha256=args.task_master_sha256, policy_uri=args.policy_uri,
            policy_sha256=args.policy_sha256, provider=provider, connection=connection,
            fresh_pdf_extraction=args.fresh_pdf_extraction,
            allow_provisional_pdf_recommendations=args.pdf_recommendation_mode == "provisional-demo",
            demo_recommendations=args.recommendation_mode == "conditional-demo",
            governed_sql_references=args.governed_sql_references,
            distribution_bundling=args.distribution_bundling,
            translator=translator,
        )
    finally:
        if connection is not None:
            connection.close()
        if credential is not None:
            credential.close()
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
