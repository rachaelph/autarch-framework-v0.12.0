# CapEx Demo V2 Direct Batch Deployment Plan

## November 23 regional E2E and HTML continuation (validation proof recorded)

> **Current status:** Deployed cj24; successful E2E SQL/source/HTML and browser verification; Finance review required

The current image, 323 tests, source/model probes and official validation pass.
The administrator loaded the missing original prep.Invoice header using
`sql/admin/load_capex_nuvolo_source_invoice_header.sql`; no new tables.
Independent worker assertions confirm all source header fields and workorder
7260914. Fresh SQL-ready run `cbe2501e-f162-4c4b-8c73-718c8ac31bd3` succeeds.
Independent SQL/source/HTML readback and fourteen actual-browser filter cases
pass. The report contains unapproved suggestions: seven lines await
classification; Nuvolo fridge-related accounting nature also requires Finance
confirmation. Potential bundling is not a confirmed financial group.

The current code adds original supporting-PO recognition without changing
invoice/allocation identities, separates potential categories from confirmed
financial groups, preserves regional boundaries, clarifies HTML count/scope
labels, and tightens source-grounded nature guidance. The 323-test targeted
selection passes; the corrected persisted E2E report remains pending on the
source-header prerequisite above. Original source readback confirms Gilbarco 20294:
LT 2 is EUR 2,157, matching the PDF; LT 1 of 16,123.79 was incorrectly paired
with EUR. Normalization now selects the populated invoice-currency amount and
preserves both original values. A uniquely matched original-PDF/ledger record
is supporting evidence, not a duplicate invoice charge. Source probes verify
60 original files, 16 packages, 27 lines and 8 exclusions. The existing cj1v report remains historical
and its missed Nuvolo flag is a known defect, not verified business truth.

The cj1w run `11ccc243-6ec6-4f0b-930b-3c6329a80b46` failed before SQL
persistence/final HTML: GPT-5.1 selected task `2119.10` outside the retrieved
per-line candidates for invoice 26322. The new candidate preserves and marks
the rejected raw response, allows exactly one source-grounded correction with
the identical candidates, and still rejects a second invalid response. Provider
failures are not handled as validation corrections. The 198-test task/ADF/
policy/asset-class selection passes, including recovery and permanent rejection.
Fresh build, official validation, deployment and completed live readback remain
required. Historical cj1w validation below does not cover this new candidate.

The fresh build attempt failed before ACR returned a run ID: Azure denied
`Microsoft.ContainerRegistry/registries/listBuildSourceUploadUrl/action` on
`cictaicusacr`. Subscription/tenant sign-in is valid; direct/inherited role
readback returned no assignments for the current account at that scope.
No identity, network, permission or saved-job change was attempted. Restore
the account's approved registry-build access before rebuilding and validating;
do not rerun the known-failing deployed image as if it contained the correction.
The affected runtime/report selection passes 304 tests. All 119 candidate
source/staging hashes matched before the denied upload. Build evidence is
`adf-20261123T231140Z-cc612adb`; no candidate image or completed corrected E2E
exists. No SQL schema changes are introduced by this correction.

The authorization blocker above is resolved using a separate, user-signed-in
CLI configuration; no Azure permission or network change was made. Build
`cj1x` succeeded with immutable digest
`d061824440ffd7aadb243fb761e095bad84f6f31986887bb7963c2ab677ef533`.
All 119 current/staged source hashes match; packaged hashes, private source
probe and official fresh-image validation are required before deployment.

All validation checks pass for cj1x only when:
- [x] Core Validation (CLI, auth, build, ARM validate, structured what-if).
- [x] Optional Bicep lint passes.
- [x] Azure Policy Validation and unchanged resource scope reviewed.
- [x] Current/staged/packaged hashes: all 119 source files match.
- [x] Fresh private source probe and static identity requirements pass.

## 7. Validation Proof — cj1x (November 24 UTC / November 23 Eastern, 2026)

- Build `cj1x` succeeded; digest
  `d061824440ffd7aadb243fb761e095bad84f6f31986887bb7963c2ab677ef533`.
  Current/staged/packaged bytes match for all 119 files. Evidence:
  `adf-20261124T001958Z-60113cb3`.
- Official `validate-deployment.ps1 -Scope group` passes CLI/auth/Bicep build,
  ARM validation and what-if using the fresh digest-only parameter file.
  Optional Bicep lint passes. The structured `--no-pretty-print` preview
  modifies exactly one existing pipeline, with no creates/deletes, saved-job,
  network, identity or RBAC change. Proof: `regional-cj1x-core-validation.log`,
  `regional-cj1x-bicep-lint.log`, `regional-cj1x-what-if.json`.
- Authoritative CLI policy readback finds seven subscription assignments and
  no resource-group assignments. Allowed locations include `centralus`;
  all five required tag names remain on the unchanged existing resource group.
  ARM validation passes the applicable enforced policies. Azure extension
  authentication is separate; this proof uses the correct Circle K CLI
  identity, not the unrelated extension identity.
- Static role verification: **Verified**. The pipeline uses the existing
  UAMI credential; the worker override retains its existing UAMI client ID
  and resource requirements. No role assignments are added. Live readback
  retains resource-scoped AcrPull, landing Blob Data Contributor, Cognitive
  Services OpenAI User and Container Apps Jobs Contributor.
- Fresh source-only probe `capex-task-determination-proof-gz2i0w9` succeeds:
  60 original file hashes, 16 packages, 27 lines, 8 exclusions; regions are
  Europe 8, Canada 4, US 4 packages. Nuvolo 001413 resolves work order 7260914.
  Gilbarco 20294 is EUR 2,157 once, with its original ledger retained.
  The probe makes no model calls, SQL writes or Blob writes.
- The 304-test affected runtime/report selection passes, including bounded
  task correction/permanent rejection and HTML behavior. Actual final category
  semantics, SQL persistence and corrected HTML still require a successful
  fresh live run; validation is not finance approval.
- Pipeline-only deployment `capex-existing-demo-cj1x` succeeds. Actual published
  readback confirms the immutable digest and `processInvoices=false` default;
  required existing worker grants remain present. Approved processing run
  `aa6c301a-6352-4d14-8cc9-e53c87aafed7` is in progress. No final SQL/report
  success is claimed until its independent readback passes.

The cj1x run above failed before final SQL/report publication. Its category
response first copied two package identities incorrectly; the retry corrected
them but changed invoice 13723's original `ÉCRAN` into a control-character
quotation. The next candidate sends readable Unicode to SQL decision prompts,
places each exact source description next to its line constraints, and returns
identity/source-specific validation feedback. It does not repair model quotes,
change accounting, widen categories or weaken exact source matching.
All 308 affected tests pass, including corrected/repeated-invalid identity and
Unicode quotation responses. A fresh immutable image and official validation
are required; the cj1x proof is historical for these subsequent edits.

All validation checks pass for the category-source candidate only when:
- [x] Core Validation (CLI, auth, build, ARM validate, structured what-if).
- [x] Optional Bicep lint passes.
- [x] Azure Policy Validation and unchanged resource scope reviewed.
- [x] Current/staged/packaged hashes: all 119 source files match.
- [x] Fresh private source/category probe and static identity requirements pass.

## 7. Validation Proof — cj1y (November 24 UTC / November 23 Eastern, 2026)

- Build `cj1y` succeeds with digest
  `e6fe0adff2b58a3cced076c44addebd26f62319f7fb0fff8e13efe14ce6a05f6`;
  all 119 current/staged/packaged hashes match. Build proof directory:
  `adf-20261124T011236Z-9a2bacec`. All 308 affected runtime/report tests pass.
- Official core helper passes CLI/auth/build/ARM validate/what-if with the
  new digest parameter file. Bicep lint passes. Structured what-if again
  confirms exactly one existing pipeline Modify and no creates/deletes,
  saved-job, network, identity or RBAC change. Logs are `regional-cj1y-*`.
- Fresh authoritative policy review finds seven subscription assignments;
  `centralus` remains allowed. Existing location and five required tag names
  are unchanged. ARM policy validation passes.
- Static role verification: **Verified**. Existing pipeline credential and
  worker UAMI relationships are unchanged. No grants are declared or changed;
  last live readback retains resource-scoped AcrPull, landing Blob Data
  Contributor, OpenAI User and Jobs Contributor. Post-deploy readback follows.
- Fresh source-only execution `capex-task-determination-proof-disroag`
  verifies 60 original hashes, 16 packages, 27 lines, 8 exclusions, the Nuvolo
  supporting PO/work order and reconciled EUR 2,157 Gilbarco invoice.
- Fresh real-model category replay `capex-task-determination-proof-ii4afzb`
  validates all 27 original identities/quotations in one call with no rejected
  response. It reads the preserved failed-run evidence and current SQL catalog,
  makes no SQL/Blob writes and remains explicitly an unpersisted partial replay,
  not a completed E2E result. Its initial helper attempt failed because the
  failed category run has no final `result.json`; the corrected helper uses
  the preserved audited stage inputs, not an invented completed result.
- Full fresh processing and final SQL/HTML verification remain required.
- Pipeline-only deployment `capex-existing-demo-cj1y` succeeds; published
  digest, `processInvoices=false` default and existing worker grants match.
  Fresh approved processing run `f896c42c-2807-4902-871c-154c702788d0`
  failed accounting validation before final SQL/HTML publication. Failed
  cj1w/cj1x/cj1y runs remain preserved.

The cj1y failure retained REVIEW for ambiguous mixed teardown/new-work-surface
attribution but set established maintenance/exclusion flags without exclusion
citations. Its retry changed nature to expense without establishing the
contextual exclusions. The new producer guidance distinguishes screening from
established accounting conclusions, maps each active exclusion to its required
SQL citation, and tells correction responses not to invent expense merely to
satisfy flags. Strict flags, SQL citations and the two-response limit remain.
All 312 affected tests pass, including uncertain mixed-cost/relocation recovery and
permanent rejection. New image/model/source/official validation and a completed
persisted E2E remain required; cj1y's proof does not validate this candidate.

Undeployed diagnostic image cj20 passed 119-file hashes, source proof and core
ARM/Bicep/policy checks, but replay also inferred capitalizable relocation
from unrelated new-furniture/flooring lines. The stronger cj21 candidate
requires source-established asset attribution rather than inferred fit-out
context. The diagnostic helper now inspects the raw governed response for
applied exception IDs; the public accounting batch intentionally omits that
extended field. A helper assertion failure is not a successful E2E outcome.

All validation checks pass for the accounting correction only when:
- [x] 1. Core Validation (CLI, auth, build, ARM validation and structured what-if).
- [x] 2. Optional Bicep lint.
- [x] 3. Azure Policy Validation and unchanged existing-resource scope.
- [x] Current/staged/packaged hash equality and fresh source probe.
- [x] Real-model failed-package accounting replay and static role verification.

## 7. Validation Proof — cj21 (November 24 UTC / November 23 Eastern, 2026)

- Build cj21 succeeds; digest
  `1ff6033062eea08c08e69b2a6e778f508b6c41aa72e30cc53ab246d1606d79e8`.
  All 119 current/staged/packaged hashes match. Evidence:
  `adf-20261124T022333Z-19c97b82`. The image build validates ADF CLI help.
  The 312-test affected selection and Pylance syntax checks pass.
- Official `validate-deployment.ps1 -Scope group` passes CLI/authentication,
  Bicep compilation, ARM validation and what-if with the fresh digest.
  Optional lint passes. Authoritative structured preview modifies exactly
  the existing pipeline, with no creates/deletes or saved-job/network/RBAC
  changes. Evidence: `regional-cj21-core-validation.log`,
  `regional-cj21-bicep-lint.log`, `regional-cj21-what-if.json`.
- Correct isolated CLI policy readback retains seven subscription assignments:
  centralus is allowed and all five required RG tags remain. Existing resource
  scope and enforced ARM policy validation pass. Evidence:
  `regional-cj1z-policies.json`, `regional-cj1z-group.json`.
- Static role verification: **Verified**. Unchanged existing UAMI credential
  starts the existing job; execution keeps the UAMI for AcrPull, landing Blob
  reads/writes, OpenAI calls and contained SQL access. No new identity,
  service relationship or role assignment is introduced.
- Fresh source execution `capex-task-determination-proof-6qnnl3y` verifies
  60 hashes, 16 packages, 27 lines and 8 exclusions. Regions remain Europe
  8 packages, Canada 4 and US 4. Nuvolo 001413/workorder 7260914 and the
  once-only Gilbarco EUR 2,157 assertions pass, without data/model writes.
- Real-model accounting replay `capex-task-determination-proof-n9mho9u`
  assesses all four original invoice 104809 lines in one call with no
  validation failure. Unspecified relocation and mixed teardown remain
  REVIEW; mixed teardown has both established flags false and no applied
  exclusions. Active SQL rules 3/4 require Review for unclear allocation;
  repair indicator 23 does not establish an expense conclusion. Evidence:
  `regional-cj21-probe-logs.json`. This replay writes no SQL/Blob and is
  explicitly not a completed E2E.
- Fresh deployment, real full processing and final persisted SQL/HTML
  verification remain required.
- Pipeline-only deployment `capex-existing-demo-cj21` succeeds; published
  immutable digest, processing=false default and existing worker grants
  are verified. Exactly one approved full processing run
  `fd38cf0d-f81e-488d-8132-8a9b26c8c27f` failed potential-tag validation.
  Its first reply omitted all lines; retry used a document dangerous-goods
  header and a quantity/price-expanded service quote instead of the referenced
  line descriptions. Accounting completed, but final publication did not.
  The cj22 producer supplies exact lineConstraints, complete-coverage feedback
  and quotation-specific feedback; header/price/translation quotations remain
  rejected and hazard notices do not establish ARO retirement context.
  All 316 affected tests pass. Final readback still gates completion.

All validation checks pass for cj22 only when:
- [x] 1. Core Validation (CLI, auth, build, ARM validation and structured what-if).
- [x] 2. Optional Bicep lint.
- [x] 3. Azure Policy Validation and unchanged existing-resource scope.
- [x] Current/staged/packaged hash equality and fresh source probe.
- [x] Real-model potential-source replay and static role verification.

## 7. Validation Proof — cj22 (November 24 UTC / November 23 Eastern, 2026)

- Build cj22 succeeds with digest
  `79f6a95e9560a97a75ac5963a8dc3b1533221537c0dca9c21813b4fa5e1e58a8`.
  All 119 current/staged/packaged hashes match; ADF CLI help is validated
  during image build. Evidence: `adf-20261124T025229Z-56ce0351`.
  The 316-test affected selection and Pylance syntax checks pass.
- Official `validate-deployment.ps1 -Scope group` passes CLI/authentication,
  Bicep compilation, ARM validation and what-if for this digest. Optional
  lint passes. Structured preview has exactly one existing pipeline Modify
  and no resource create/delete or saved-job/network/RBAC changes. Evidence:
  `regional-cj22-core-validation.log`, `regional-cj22-bicep-lint.log`,
  `regional-cj22-what-if.json`.
- Authoritative isolated CLI policy proof retains seven subscription
  assignments, allowed centralus and all five existing RG tags; applicable
  enforced ARM validation passes. Evidence: `regional-cj1z-policies.json`,
  `regional-cj1z-group.json`. Static role verification is **Verified**:
  unchanged existing UAMI/data-operation relationships and scoped grants;
  no new relationship or role is introduced.
- Fresh source execution `capex-task-determination-proof-x1mv5b6` verifies
  60 original hashes, 16 packages, 27 lines, 8 exclusions, regional counts,
  Nuvolo 001413/workorder 7260914 and once-only Gilbarco EUR 2,157.
- Real-model potential replay `capex-task-determination-proof-cvy8k13`
  returns all 27 lines with valid original line-description quotations in
  one call and no validation failure. It reports 15 potential bundling and
  8 potential repair signals, no ARO signal. These are non-final probe
  signals, not confirmed financial groups or completed E2E counts.
  Source/replay evidence: `regional-cj22-probe-logs.json`; no SQL/Blob writes.
- Fresh full-run SQL/HTML readback and semantic audit remain required.
- Deployment `capex-existing-demo-cj22` is blocked: Azure now denies
  `Microsoft.Resources/deployments/validate/action`. Immediate effective
  permission readback shows only `*/read`; earlier Contributor validation
  proof was valid when run, but deploy authorization is no longer effective.
  Published pipeline readback still contains cj21, and no cj22 processing
  run was submitted. Reactivate approved PIM access and refresh the isolated
  CircleK-AzureCLI-PIM session before retrying deployment; do not process
  the old image or claim a corrected successful HTML. Evidence:
  `regional-cj22-effective-permissions.json`,
  `regional-cj22-denied-pipeline-readback.json`.

The November 24 morning isolated CLI refresh restores effective Contributor
permissions. All 119 current/runtime hashes still match cj22, and the official
core helper plus structured what-if pass again: exactly one existing pipeline
Modify. Pipeline-only deployment now succeeds, with the immutable cj22 digest,
processing=false default and unchanged worker grants verified. Exactly one
approved full run `9d5ea44e-635b-4763-9da1-42fa951076c0` is in progress.
Evidence: `regional-cj22-pim-core-recheck.log`, `regional-cj22-pim-what-if.json`,
`regional-cj22-deployment.json`, `regional-cj22-pipeline-published.json`.
Final persisted source/SQL/HTML and semantic/browser verification still gate
completion; the earlier denial and failed runs remain historical.

Morning run `9d5ea44e-635b-4763-9da1-42fa951076c0` failed at the initial
SQL connection, before `run_adf_batch`, with ODBC HYT00 login timeout.
Azure SQL is Online/Available and configured serverless with 60-minute
auto-pause. A separate worker-side read-only `SELECT 1` subsequently passes
and confirms zero assessments for that failed run; no network or database
configuration was changed. SQL readiness proof:
`regional-cj22-sql-readiness-logs.json`. After this verified recovery, one
SQL-ready retry `94dc9382-02a7-4a9e-9159-1020a3005939` is in progress.
Do not describe the startup-failed run as having completed invoice processing.

SQL-ready run `94dc9382-02a7-4a9e-9159-1020a3005939` subsequently failed
accounting validation: two repainting lines correctly cited the routine
maintenance exclusion for OPEX but set a repair-indicator flag without a
supplied indicator citation. Both audited replies repeated this mismatch.
Cj23 supplies each indicator's required SQL citation and line-specific
feedback. When no supplied indicator applies, the model may leave its flag
false while retaining independently established OPEX and valid exclusion
citations; no citation or match is invented. Strict validation remains.
All 320 affected tests and syntax checks pass. New immutable build cj23 is
`32fadbe9c7ae2244ca80dbab8eeda65d3216278296ca920e8194de189462f223`.

All validation checks pass for cj23 only when:
- [x] 1. Core Validation (CLI, auth, build, ARM validation and structured what-if).
- [x] 2. Optional Bicep lint.
- [x] 3. Azure Policy Validation and unchanged existing-resource scope.
- [x] Current/staged/packaged hashes and fresh source probe.
- [x] Real-model repainting replay and static role verification.

## 7. Validation Proof — cj23 (November 24, 2026)

- Build cj23 digest:
  `32fadbe9c7ae2244ca80dbab8eeda65d3216278296ca920e8194de189462f223`.
  All 119 current/staged/packaged hashes match; image build validates CLI
  help. Build evidence: `adf-20261124T134138Z-e8030990`.
  The 320 affected tests and Pylance syntax validation pass.
- Official core helper passes CLI/auth/build/ARM validation/what-if;
  optional Bicep lint passes. Structured preview modifies exactly one
  existing pipeline, with no resource create/delete or saved-job/network/
  RBAC changes. Applicable enforced ARM policy validation passes; prior
  seven-assignment policy proof and required RG tags remain applicable to
  this unchanged scope. Evidence: `regional-cj23-core-validation.log`,
  `regional-cj23-bicep-lint.log`, `regional-cj23-what-if.json`.
- Static role verification: **Verified**. Existing UAMI credential and
  worker data operations/grants are unchanged; no new relationship or role.
- Fresh source execution `capex-task-determination-proof-2jo3j9r` verifies
  60 original hashes, 16 packages, 27 lines, 8 exclusions, region counts,
  Nuvolo workorder 7260914 and once-only Gilbarco EUR 2,157.
- Real-model painting execution `capex-task-determination-proof-wt7jgxr`
  assesses all three original invoice 26322 lines as OPEX_BY_NATURE/OPEX,
  with valid routine-maintenance exception citations, in one call with no
  validation failure. Unproven catalog-indicator flags remain false without
  changing the independently established expense. Source/model proof:
  `regional-cj23-probe-logs.json`; no SQL/Blob writes, not a completed E2E.
- Full processing and final current-run SQL/source/HTML/browser verification
  remain required before claiming completion.
- Pipeline-only deployment `capex-existing-demo-cj23` succeeds; published
  digest, processing=false default and existing worker grants are verified.
  Approved full run `afda17dd-1745-4377-a8e2-1507ca3676f1` failed potential-tag
  validation before final publication. Both raw responses borrowed evidence
  from separate European ledger invoices with a shared ID prefix. Source
  validation correctly rejected that evidence.
- Cj24 scopes SQL-governed potential screening to one invoice/package per
  audited request, preserving the bounded correction and all source/citation
  validators. Shared workbook/project/site/classification does not merge
  invoices. Unknown evidence feedback lists allowed same-package line IDs.
  Legacy non-SQL batching is unchanged. 323 affected tests and Pylance syntax
  validation pass. A new immutable build, original-source/model proof and
  official validation are required before deploying this candidate.

All validation checks pass for cj24 only when:
- [x] 1. Core Validation (CLI, auth, build, ARM validation and structured what-if).
- [x] 2. Optional Bicep lint.
- [x] 3. Azure Policy Validation and unchanged existing-resource scope.
- [x] Current/staged/packaged hashes and fresh 60-source probe.
- [x] Real-model invoice-isolated screening of all 16 packages/27 lines.
- [x] Static role verification for the unchanged worker identity and grants.

## 7. Validation Proof — cj24 (November 24, 2026)

- Immutable image digest:
  `ff0b0eaed8e21317d821d4f9e8cbdf58e956eb7eda9fd8f8d64cadd0c807e795`.
  Build `adf-20261124T140552Z-2c98f227` validates the separate CLI help.
  All 119 current/staged/packaged hashes match; 323 affected tests and Pylance
  syntax checks pass.
- Official core helper passes; lint passes with the existing SQL hostname
  warning. Machine-readable what-if confirms one existing pipeline Modify,
  no resource Create/Delete (116 Ignore and 2 NoChange are untouched resources).
  ARM validation passes applicable enforced policy. Existing region/RG tags
  and seven-assignment policy proof remain applicable to this unchanged scope.
  Evidence: `regional-cj24-core-validation.log`, `regional-cj24-bicep-lint.log`,
  `regional-cj24-what-if.json`.
- Static role verification: **Verified**. The existing UAMI credential,
  worker data operations and grants are unchanged. Live readback confirms
  AcrPull, landing Blob Data Contributor, Cognitive Services OpenAI User and
  Container Apps Jobs Contributor. Evidence: `regional-cj24-worker-roles.json`.
- Fresh source execution `capex-task-determination-proof-sky0ozu` verifies
  all 60 original hashes, 16 packages, 27 lines, 8 exclusions, regional scope,
  Nuvolo workorder 7260914 and once-only Gilbarco EUR 2,157. No SQL/Blob writes.
- Initial private replay failed its input-completeness assertion before any
  model call; that current failed-run audit does not contain every task
  suggestion. The corrected replay uses the previously verified complete
  original 16-package/27-line source/task audit, not fabricated suggestions.
  Execution `capex-task-determination-proof-oa9kqv6` succeeds: all 16 original
  packages/27 lines screened in 16 single-invoice calls, zero validation
  failures, no SQL/Blob writes. Probe signals: 13 potential bundling, 9
  potential repair/maintenance, zero ARO. These are unpersisted screening
  signals, not final category counts or confirmed financial groups.
  Equipment-only and uncertain service signals remain human-review candidates,
  not evidence of committed installation costs or approved capitalization.
  Evidence: `regional-cj24-replay-logs.json`.
- The complete official validation workflow authorizes Validated status.
  Pipeline-only deployment `capex-existing-demo-cj24` succeeds; published
  immutable digest and processing=false default are verified.
  Approved full run `33138dd5-3266-41c7-b639-5568da461114` passed all model
  stages but failed SQL persistence: source invoice 001413 has no prep.Invoice
  header for its original identity. Independent readback confirms zero
  assessments committed for that run.
- Runtime INSERT permission on prep.Invoice is absent. The signed-in
  terminal's SQL connection is blocked by Deny Public Network Access; no
  network or permission change was attempted. The approved SQL administrator
  must run `sql/admin/load_capex_nuvolo_source_invoice_header.sql` through the
  existing private access path. This guarded source-only load creates no
  tables and overwrites no conflicting invoice. Original source confirms
  TRANSPAL INC / 001413, CAD 1,072.43, 2026-04-19, source ABBYY and supporting
  Nuvolo workorder 7260914. Evidence: `regional-cj24-source-header-logs.json`.
  After exact header readback, a fresh full run is required; the failed run
  and its incomplete report are not relabeled successful.
- Administrator execution returns NUVOLO_SOURCE_HEADER_READY. Independent
  read-only worker `capex-task-determination-proof-5g8f4cb` verifies the exact
  header, including original date/vendor/CAD total, NULL main PO, ABBYY
  attribution and Nuvolo workorder 7260914. Published cj24 digest is verified
  again. Exactly one fresh approved SQL-ready run
  `cbe2501e-f162-4c4b-8c73-718c8ac31bd3` is submitted; final acceptance pending.
- That fresh full run succeeds. Read-only acceptance execution
  `capex-task-determination-proof-9all2v8` verifies 16 packages / 27 lines /
  8 excluded records and all 60 original hashes; exact current-run SQL
  counts and FK joins confirm 17 native task suggestions, 10 native EU
  asset-class suggestions, 27 assessments, 16 review documents and 1 import.
  Nuvolo has 2 flagged lines with workorder 7260914; Gilbarco 20294 is EUR
  2,157 once, with its matching ledger retained as supporting evidence.
- Actual primary categories: CAPEX 8; potential bundling 4; below-threshold
  OPEX 3; OPEX by nature 3; Nuvolo R&M 2; unclassified 7. All seven catalog
  options are present; missing-site CAPEX and ARO legitimately have zero
  outcomes. 11 potential bundling signals are distinct from 0 confirmed
  financial groups; 17 allocation/bundling reviews remain.
- All 27 recorded-line rationales were inspected. Repainting remains OPEX
  by nature; unspecified relocation and mixed teardown remain REVIEW.
  **Finance caveat:** Nuvolo identifies the original PO/workorder, not final
  accounting nature. The fridge-delivery/replacement line's rationale admits
  unresolved attribution but returns OPEX_BY_NATURE. Do not present that
  nature as approved; Finance must review the new-fridge/removal/service
  allocation. The recorded model output is preserved rather than silently
  rewritten. The seven unclassified lines likewise need source clarification.
- Published actual report:
  `https://cictaicusst.blob.core.windows.net/landing/capex/output/html/cbe2501e-f162-4c4b-8c73-718c8ac31bd3/review.html`.
  HTML SHA256:
  `c99ab01743e2c1dcf0c9da9feaa1fe56b2219507dcf4b0cbd3f8c69e932bc8c6`.
  Blob/snapshot/SQL identities match. Local recovery checks all 140 indexed
  base64 chunks and the exact SHA256; no report content was altered.
  Integrated-browser page handles failed, so isolated headless Microsoft
  Edge verifies all 3 regions, 7 categories, Nuvolo/ARO flags and actual
  group/potential-signal filters: 14 cases, zero page errors.
  Evidence: `regional-cj24-final-verified.json`,
  `regional-cj24-final-verification-logs.json`,
  `regional-cj24-browser-verification.json`.

**Historical verified live outcome:** run `2cb29837-80f9-427e-beb8-b0bfca9a89bb`
succeeded. Independent readback confirmed 60 original files, 17 packages,
28 SQL assessments, 17 native task suggestions and 11 native asset-class
suggestions with exact current-run FK links. The actual HTML is in Azure
Storage and its Blob/snapshot hashes and twelve browser filter cases pass.
Two ambiguous descriptions remain explicitly awaiting classification;
zero recorded bundles and 17 allocation reviews reflect missing evidence,
not a fabricated demo result. The failures below are historical.

The cj1u approved processing run `32bb9506-1489-4ecb-a349-59ef1d71bc89`
passed every PDF extraction, including FERTB8's three priced charges, and the
previously failing Canadian task retrieval. Sixteen of seventeen packages
completed classification/accounting; one EU package selected an unknown or
ineligible asset-class code. The run stopped before SQL persistence/HTML.
The new candidate hides globally ineligible class menu entries and audits one
bounded source-grounded correction without changing allowed codes, amounts or
evidence. Repeated invalid responses still fail. Eighty-eight directly affected
EU/ADF/Canadian tests pass; new immutable-image validation is required.

All validation checks pass for cj1w only when:
- [x] Core Validation (CLI, auth, build, ARM validate, structured what-if).
- [x] Optional Bicep lint passes.
- [x] Azure Policy Validation and unchanged resource scope reviewed.
- [x] Current/staged/packaged hashes: all 119 source files match.
- [x] Fresh private source probe and static identity requirements pass.

## 7. Validation Proof — cj1w (November 23, 2026)

- Immutable image:
  `cictaicusacr.azurecr.io/capex/demo-v2-adf@sha256:c593b4f3bcc7dc6624fed19c6e742613483d02461e9524cac0a0a2b852810f0d`.
  ACR build `cj1w` validates the CLI; all 119 current/staged/packaged source
  hashes match. Evidence directory: `adf-20261123T220208Z-dde4c033`.
- Official `validate-deployment.ps1 -Scope group` using
  `infra/data-factory/capex-existing-demo.bicep` and the fresh digest-only
  parameter file passes CLI/auth/build/ARM validation/what-if. Bicep lint passes.
- Machine-readable `az deployment group what-if --no-pretty-print` confirms
  exactly one existing `pl_capex_intake_check` pipeline modification and no
  resource creates/deletes. No saved job, network, identity or role change.
- Azure MCP returns eight applicable policy assignments. Authoritative
  `listofAllowedLocations` includes `centralus`; existing tags and location
  remain unchanged, with no new resources.
- Static role verification: **Verified**. Existing UAMI credential and
  execution identity relationships remain unchanged; no new role assignments
  are declared. Live readback confirms resource-scoped AcrPull, landing Blob
  Data Contributor, OpenAI User and existing Jobs Contributor.
- Fresh private image probe `capex-task-determination-proof-7i8766w` verifies
  all 60 original file hashes, 16 packages, 27 lines and 8 exclusions. Invoice
  001413 resolves original supporting PO FWKD7260914. Gilbarco 20294 is EUR
  2,157 exactly once, with its original ledger retained as supporting evidence.
  Probe performs no model calls, SQL writes or Blob writes.
- The 319-test affected selection passes. Follow-up normalization/intake
  selection passes after fixture consistency changes. Pylance reports only
  unresolved installed-package imports in its selected editor environment;
  the chosen runtime and built-image imports/build checks pass.
- Source/model/category semantic accuracy still requires the approved live
  E2E and final SQL/report readback; this proof does not assert finance approval.

The cj1t run `b86ed2f8-062b-41f1-9499-2f7c6b4cba05` failed before SQL
persistence when retrieval returned a control character instead of the catalog's
en dash. Private readback confirms a unique match to the supplied catalog label.
The new candidate accepts only unique case/diacritic/punctuation-equivalent
labels within that same catalog, retaining raw responses and auditing rejected
labels. It also replaces uncited component narration with existing cited context
and quoted narration with exactly matched original PDF text, preserving original
narration in the audit. The 154-test affected selection passes. No final E2E
SQL commit or final HTML has yet been verified. All validation below remains
historical until the new immutable digest is freshly validated.

All validation checks pass for cj1u only when:
- [x] Core Validation (CLI, auth, build, ARM validate, structured what-if).
- [x] Optional linting: existing SQL endpoint compilation warning reviewed.
- [x] Azure Policy Validation: inherited constraints and unchanged resource scope.
- [x] Current-byte packaging hashes and private source replay verified.
- [x] Static identity requirements unchanged; no role/network/job changes.
      Live grant verification follows publication.

The cj1s full run `784b844d-2390-48a3-8846-6cddd801935f` stopped at
PDF extraction on an upstream Azure OpenAI HTTP 500, before SQL persistence.
The candidate now wraps the unchanged Azure provider with the repository's
existing `make_resilient` helper, matching the normal provider factory's
bounded retry behavior. Source/financial validation is unchanged. The 116-test
affected selection, including transient recovery and existing resilience tests,
passes. Last deployed cj1t digest:
`398bcbf2c80775a6d2b9392accd8545b1c523f67f20d6b0d9ab0aee86af5c7c4`.

Both updated full runs stopped before completion. The cj1p run
`07f61fca-49ed-4930-ae38-3b15ad68daf5` corrected decimal spelling on retry
but still returned an unpriced installed-software component as a null-amount
charge. The subsequent prompt-only v7 probe also failed. Neither result is
a completed E2E demo and no final HTML is verified.
The new candidate retains untouched raw model responses while auditing only
unambiguous decimal-comma representations. Explicitly cited unpriced installed
components become reviewed context, never invented zero-value charges.
Unknown charge amounts and ambiguous three-digit comma values still fail.
Original supporting-export roles, row counts and reference rows are exposed
in the manifest/HTML without promoting PO totals, approvals or allocations.
Fresh immutable build, one-PDF proof and official validation are required.
All prior `Validated` records below apply only to their stated historical digests.

Run `959a2a57-15f9-409c-82e2-84573ea288ab` passed actual intake but failed
at schema validation of its first PDF extraction: localized decimal-comma
strings and a null charge amount. No final HTML was completed. Continuation
cj1p adds explicit canonical numeric serialization, source-grounded non-charge
note handling and one audited schema retry within the two-attempt maximum.
It does not coerce or invent financial facts. Seventy directly affected
extraction/worker/HTML/bundling tests pass, including failed-first/valid-second
and permanently malformed output. Current digest:
`a9d1760933f0070be2e030c86b0c7a7187afca1833b2bc761861b13994c7ca79`.
Prior cj1n validation below is historical for this subsequent candidate.

The first regional execution failed before model processing because live sources
were loose CSV/PDF exports and nested folders. The authorized continuation
recursively includes both invoice folders, preserves each source member, allows
explicitly reviewed Canadian CSV-only exports, and includes source evidence in
HTML. Original JSON exports and nested JPGs are retained as supporting evidence.
Repeated source positions use unique row-based workflow IDs with preserved
original positions and explicit review. Canadian native task validation is
scoped to the selected published sheet, not the batch US catalog.
Build `cj1n` pins digest
`258ea94a67a2666ab2219e9785320ce6adb5b703e66b48b120385d98e6d036dd`;
353 affected intake/adapter/Canadian/worker/SQL/policy/bundling/HTML tests pass.
Prior cj1g validation below is historical, not approval of this new candidate.

The user authorizes a full updated E2E run and publication of its actual HTML
to `cictaicusst/landing/capex/output/html/<workflow-run-id>/review.html`.
Use the current regional inputs, published US/Canadian task and EU asset-class
catalogs, seven-category SQL-governed assessment, Nuvolo and supporting flags,
and opt-in distribution-safe review-only bundling. Canadian non-EC-to-MACS
routing remains a disclosed temporary POC assumption, not production authority.
Do not substitute the offline mock preview or the older four-file batch.

Direct local Blob inventory currently returns 403 AuthorizationFailure, despite
a working Azure CLI sign-in. Use only the already-approved private worker/ADF
route; do not change networking, permissions, saved jobs or source data.
The currently published worker lacks these source updates. Build an immutable
candidate using the existing shared ACR route without scaling private pools.
The allowlisted build must include the HTML template; the image smoke test
must verify that the installed review module can find it.

All validation checks pass for this candidate only when:
- [x] Core Bicep validation: CLI/auth/build/ARM validate/what-if with the candidate digest.
- [x] Optional lint: compilation diagnostics reviewed.
- [x] Azure Policy/provider validation and inherited-resource constraints reviewed.
- [x] Targeted regional/catalog/Nuvolo/HTML and packaging checks pass.
- [x] What-if changes only the existing approved pipeline/dataset continuation;
      no RBAC/network/saved-job changes, replacement or deletion.

Candidate proof:
- Shared ACR build `cj1g` succeeded. Immutable image digest:
  `487797c80ee01177cadeff949c168cfc36259da3c90265076d70129a5188c00a`.
- All 119 packaged-source hashes match current code, including Canadian routing
  and the HTML template. Installed-module HTML/ODBC/PDF/CLI smoke checks passed.
- The affected runtime regression selection passed 337 tests. Infrastructure
  checks passed 26 tests with the previously documented verifier-regex test
  excluded; it rejects a table-variable INSERT and is unrelated to this release.
- Official core helper passed CLI/auth/Bicep compilation/ARM validation/what-if.
  The structured preview modifies exactly two existing resources: the landing
  dataset folder default and the intake pipeline. Other resources are ignored
  or unchanged; the helper's text occurrence counters are not resource counts.
- Subscription/inherited policy review confirms Central US is allowed, existing
  required tags are retained, and no blocked resource type or network change.
- Static role review retains the approved UAMI and its existing Blob Data
  Contributor/OpenAI user/ACR pull and operator-reported SQL grants. There are
  no new role assignments. Local Blob 403 remains a separate access limitation.
- Digest-pinned parameters, before snapshots and structured what-if are retained
  in the session workspace as `regional-e2e-*` validation evidence.

Acceptance requires one new completed RunId, source and committed-result counts,
actual model evidence, a stored HTML hash matching the completed run, and
explicit disclosure of any legitimate Review or missing allocation results.
The private worker must verify actual source/catalog/distribution access;
errors must stop execution without a success marker or mock output.
The prior validation status below applies only to historical releases.

> **Status:** Validated

> Validation/publication below covers deployed **cj1f only**. The subsequent
> user-confirmed invoice-line USD basis is implemented in source, not deployed
> or covered by that Azure validation. It retains never-capitalize/expense
> precedence and defers bundling/site-project exceptions. A new candidate needs
> explicit publication authorization and the full validation workflow.

## Current USD policy and budget FX continuation (deployed and verified)

The user authorizes correction of the policy reference, a governed budget-rate
table and preservation of original/converted amounts. The supplied F27 FX Rate
schedule is preserved in preview-first import 012 with user-provided inclusive
FY27 dates 2026-04-27 through 2027-04-25. The user reports successful migration
019, activation of policy 011 from 2026-04-27, and import of ten approved Global
F27 rates through script 012. Candidate read-only private-network preflight
independently verified these prerequisites before publication.
Authoritative site/project links are not yet available. The user explicitly
authorizes building, validating, publishing and running this continuation.
Use original source currencies and approved effective USD-per-source-unit
budget rates only; missing/ambiguous rates require review. Preserve per-run
line amounts in capex.InvoiceLineAmount atomically with assessments/handoff.
Do not overwrite prep source amounts, historical runs or archived policies.

The new policy records the USD 1000 expenditure threshold and the joint
USD 300 site / USD 30000 project exception. The asset/expenditure assessment
basis is not confirmed, and site/project data is not authoritative. Capitalizable
nature remains REVIEW; do not invent grouping, project expenditure, budget FX
or discretionary approvals. Nature-based expense conclusions remain possible.
The prior cj1d worker/run below retained the earlier synthetic rules; the current
accepted release is cj1f, with execution and monetary acceptance in Section 7.

Publication prerequisites for this continuation:
- [x] DBA applies migration 019 and reviews/activates policy 011 with a confirmed date.
- [x] Confirm direction/scope and approval for import 012, or disclose unavailable rates.
- [x] Build/test new immutable worker and complete official candidate validation.
- [x] Publish only after explicit deployment authorization and successful validation.
- [x] Verify a new run's converted/original amounts and review reasons independently.

All validation checks pass for this continuation only when:
- [x] Bicep recipe 1: official core helper passes CLI/auth/build/ARM validate/what-if.
- [x] Bicep recipe 2: compilation has no errors; existing endpoint-linter warning documented.
- [x] Bicep recipe 3: applicable Azure Policies and provider validation pass.
- [x] Targeted regression tests, explicit-interpreter typing and immutable build pass.
- [x] Candidate read-only SQL preflight verifies active policy, ten approved rates,
      effective dates and required line-amount permissions.
- [x] Structured what-if changes only the existing pipeline override image;
      existing UAMI, saved job, datasets, network and RBAC remain unchanged.

## Current TaskMaster description correction and rerun

The user explicitly requests `TaskMaster.description`, not assetCategoryMajor
or assetCategoryMinor, as the NA task label, and authorizes publication/rerun.
Preserve taskCode and EU asset-class codes. The selected description feeds
`task.TaskSuggestion.assetClassCode`; `SuggestedAssetClass` is its computed alias.
Do not rewrite historical rows or immutable run evidence.

The reported `5220A` mismatch was reproduced in four focused regression cases.
Correct all three task-resolution paths; their label is derived deterministically
from the selected governed row, not generated by GPT. The affected task/native
SQL/governed-policy test selection passed after correction. The read-only SQL
acceptance script now also rejects description/category mismatches.

Previous blocker: the safe build failed before scheduling because Azure denied
`Microsoft.ContainerRegistry/registries/listBuildSourceUploadUrl/action`.
Registry effective permissions showed only read access. The user was unavailable
to refresh the intended login/reactivate existing approved build access.
The refreshed CLI authorization succeeded on November 12 UTC. Corrected ACR build
`cj1d` succeeded, deployment `capex-task-description-cj1d` published the validated
image-only change, and fresh ADF run `c2071ca2-de3b-11f1-9fad-84b1e26420af`
succeeded. Independent read-only SQL/source acceptance also succeeded.
The affected regression selections passed; explicit-interpreter Pyright for all
three changed producers reports zero errors/warnings. The initial default
Pyright environment could not resolve installed LangChain imports; using the
same interpreter as the successful tests resolved that configuration issue
without changing dependencies.

Pre-deployment checks for the corrected image:
- [x] Reproduce the actual mismatch and pass affected regression tests.
- [x] Build the new immutable worker and verify its packaged-source hashes.
- [x] Run official CLI/auth/compile/ARM validation and inspect full what-if.
- [x] Confirm image-only existing pipeline change; no saved-job/RBAC/network changes.
- [x] Record current proof and complete the official validation workflow.

Post-deployment acceptance:
- [x] Run a fresh ADF workflow and verify its named worker.
- [x] Read back actual SQL task labels, including `5220A` -> `SHELVING`, and
      reconcile the original four sources/ten invoices with regional stores.

## Current SQL-governed regional invoice continuation

The user explicitly authorizes implementation, publication and an actual ADF run
using GPT-5.1 and the existing SQL references. ZIP sources route to NA TaskMaster;
XLSX sources route to EU assetClassMaster. Read SQL thresholds, contextual exclusions,
repair/maintenance indicators, ARO indicators and assessment outcome categories.
Persist primary categories and independent repair/ARO flags on assessments.
Bundling is deferred, not evaluated or represented as a negative finding.

Read-only private-network execution `capex-task-determination-proof-4lh8zrn`
succeeded and confirmed the expected two ZIP/two XLSX inputs, 761 TaskMaster rows,
79 EU classes, three thresholds, three exclusions, 31 repair indicators, 22 ARO
indicators and seven categories. All required reference SELECT permissions exist.
Threshold rows explicitly remain UNAPPROVED SYNTHETIC DEMO / UNIT_COST_GTE rules.
The new mode uses their actual SQL values, never hardcoded currency replacements,
FX, invented unit costs or line-amount proxies. Missing unit-cost facts require
Review for capitalizable nature; nature-based expense conclusions remain possible.
Policy effective dates are evaluated as of the disclosed demo-run date.

Scope remains existing resources/UAMI only. Do not change saved job definitions,
network rules, RBAC, source invoices, or historical application rows. Do not clear
prep.InvoicePackage. The only publication change is the existing ADF execution
override image and explicit governed-SQL mode argument.

All validation checks pass for this continuation only when:
- [x] Core helper passes CLI/auth/build/ARM validate/what-if.
- [x] Full structured preview shows only the existing ADF override image/mode.
- [x] Azure Policy validation passes; no RBAC/network/resource expansion.
- [x] Focused policy/routing/category/flag/transaction tests and worker build pass.
- [x] Candidate image loads the real SQL references and confirms category UPDATE
      permission through the existing private-network job without application writes.

Required post-deployment acceptance, not a pre-deployment validation claim:
- [ ] Same-run independent SQL/source evidence verifies all ten invoices and
      their actual extracted lines, regional stores, categories and screened flags.

Validation scope: this continuation only; historical proofs below do not validate
the new worker. Reference-table permissions/schema were checked read-only.

## November 11 conditional business-recommendation continuation

The user explicitly requested actual task suggestions and CapEx/OpEx advice,
not merely green execution or placeholder rows. Reuse the existing subscription,
resource group, UAMI, SQL stores and ADF pipeline; saved job definitions and
network/RBAC settings remain unchanged.

The new default-off `recommendationMode=conditional-demo` opts into semantic
selection from the complete, deduplicated real TaskMaster catalog; explicitly
unapproved native USD 1000 / EUR 1000 / DKK 7500 thresholds with no FX; and
conditional expenditure-basis advice when a source unit price is unavailable.
Missing quantities/prices remain null. Line amounts are never represented as
printed unit prices. Conditional assumptions are persisted in evidence,
assessment category and rationale. Cross-region US catalog use is a demo
reference, not an approved European mapping. Unknown task codes and genuinely
ambiguous nature/asset attribution may still require Review.

The cj17 SQL quality check found unsupported specialized task hypotheses.
The cj18 continuation supplies actual catalog descriptions during category
retrieval and explicitly requires evidence for specialized task qualifiers.
These remain model suggestions, not finance-approved regional mappings.
Live no-SQL checks across all ten invoices recovered general Bruegmann
SHELVING suggestions and withheld unsupported EV/terminal selections.
Furniture and food-equipment mappings still require domain validation;
do not describe model-selected codes as approved mappings.

The cj18 all-ten acceptance check exposed a fresh Kimley PDF extraction whose
line sum did not match its extracted subtotal. That run correctly retained ten
non-model Review lines rather than bypassing arithmetic validation. The next
worker permits one audited re-extraction of the same original PDF only for
this arithmetic failure in explicit conditional-demo mode. Both responses and
validation feedback are retained; persistent inconsistency still blocks the
invoice. No source amount is automatically changed or fabricated.

The cj19 run `5558f925-648f-4ed4-ae47-71937e00163a` covered all ten invoices
and persisted 29 model assessments/bundle decisions, including nine Kimley task
codes and six Bruegmann SHELVING codes. The independent acceptance check rejected
the residual generic-electrical-to-EV task selection. The next worker withholds
EV CHARGING EQUIPMENT candidates in conditional-demo mode unless the source line
explicitly identifies EV/EVSE/electric-vehicle/vehicle-charging context. The rule
uses the catalog asset family, not a particular invoice ID or hardcoded task code.
It preserves explicit EV suggestions and leaves unsupported generic electrical
work for Review. No historical SQL rows are overwritten.

Kimley's missing PDF currency may be corroborated from the actual pinned
ABBYY archive Currency field, with separate provenance and the original PDF
null retained. Conflicting currencies and all other hard extraction gates
still block. No invented asset context or forced positive bundles.

All validation checks pass for this continuation only when:
- [x] Core validation helper passes CLI/auth/build/ARM validate/what-if.
- [x] Full structured preview changes only the existing pipeline override
      image and explicit recommendation-mode argument.
- [x] Azure Policy validation passes; no RBAC/network/resource expansion.
- [x] Targeted mode/strict-contract/SQL/infra regressions and worker build pass.
- [ ] Same-run SQL demonstrates actual resolved suggestions and conditional
      CapEx/OpEx outputs, with exact invoice/line coverage and residual reviews.

Validation scope: November 11 approved ADF UAMI continuation only, following the
official azure-validate workflow and its UpdateStatus instruction. Historical
workloads below are not retroactively certified.

Generated: 2026-11-04

## November 11 current ADF-to-SQL demo continuation

The user clarified that real analyst review/audit and Power Apps are deferred.
The current completion boundary is ADF through actual GPT task/accounting/
bundling decisions and same-run SQL persistence, plus a truthful presenter
walkthrough. No browser analyst action is required for this increment.

The bounded worker change adds explicit `pdfRecommendationMode=provisional-demo`
for this publication. Template and CLI defaults remain strict. Missing invoice
date, quantity/unit cost and header-adjustment details may proceed only as
provisional recommendations with their null values, original warnings and
AWAITING_ANALYST status retained. Low confidence, missing currency or core
identity/amount evidence, inconsistent known arithmetic, invalid dates and
out-of-range page references still block model decisions. Unsupported EUR/DKK
regional/native-currency references still produce non-model Review.

ADF-only extraction prompt v3 explicitly requests the visible invoice date
with its page/quote; no source-specific values are hardcoded. ACR cj14 built
digest `e843176c81a289f68322fb64ab9c210ec76241f604747f6a12b0bcaaaa6f7e7a`.
Selected extraction/worker/SQL/infra tests passed except a misplaced test
assertion, which was corrected and its focused tests then passed. Changed
production modules report zero Pyright errors.

Validation checks for this publication:
- [x] Official core helper: CLI/auth/build/ARM validate/what-if pass.
- [x] Full structured preview modifies only the existing pipeline override
      image and explicit PDF recommendation mode; no saved job, identity,
      RBAC, network, dataset or credential changes.
- [x] Worker image builds with ODBC/PDF/CLI and workbook construction checks.
- [x] Strict defaults, warning retention, hard failures and all three model
      stages are covered by targeted regressions.

Deployment `capex-adf-cj14-20261111` Succeeded. Actual processing RunId
`4156fe29-9f0a-42cb-8cb3-ce96cf82f6bb` Succeeded at 14:55:39 UTC, worker
`capex-task-determination-proof-q4l3jjl`. Five real model requests/responses:
two extraction, one task, one accounting, one bundling. SQL contains 29 tasks,
29 linked assessments, eleven model NO_BUNDLE decisions, zero groups, ten
review documents and one handoff. Eleven lines are model-backed and eighteen
are non-model exceptions. All29 recommendations remain Review; no task codes
were resolved. This is technical completion of the requested ADF-to-SQL flow,
not a claim of approved or positive business classifications.

Independent read-only verifier `capex-task-determination-proof-wkaevlh`
Succeeded, proving all three model stages, `ADF_SQL_REVIEW_VERIFIED`, source
document hashes, and the final presenter query including task-resolution and
nature counts. The saved proof/Friday image digests, timeouts, manual
parallelism1 and retry0 were read back unchanged.

## November 11 approved ADF UAMI continuation

The user supplied Ehsan's approval and requested autonomous execution. Live
inspection confirmed the existing `cict-ai-cus-capex-id` UAMI has Container
Apps Jobs Contributor at the existing proof-job scope. No additional RBAC
assignments are requested. Approval covers attaching that identity to the
existing factory, adding `cred_capex_uami`, selecting it for ARM Web activities,
and completing the original-invoice batch/review rehearsal.

Standalone Bicep continuation uses `infra/data-factory/capex-adf-identity.bicep`
and `infra/data-factory/capex-existing-demo.bicep` with explicit
`armCredentialName=cred_capex_uami`. Retain the current system identity, tags,
writable factory properties, Blob linked service and saved job definitions.
Use fresh ARM snapshots for parameters; exclude read-only response metadata.
No new top-level services, identity resources, SQL tables or role assignments.
Initial UAMI deployment used cj12. The corrected cj13 worker candidate is
`3f9239c659b7f36372e8e7eba75a7b763ba26fe4bac1af101485ae30a8c26a11`;
its workbook validator fix passed local regressions and its Python 3.12
container construction smoke test. Image-only publication requires refreshed
pipeline validation/preview before another original-source run.

The refreshed validation completed and deployment `capex-adf-cj13-20261111`
Succeeded. Run `54208739-dea8-462b-9778-98ff7f0e876d` and worker
`capex-task-determination-proof-2sorcdy` Succeeded. Read-only same-run verifier
`capex-task-determination-proof-wv07ksm` returned `ADF_SQL_REVIEW_VERIFIED`.
It reconciled ten review documents and thirty non-model Review task/assessment
rows. The two GPT calls were PDF extraction only; no task/accounting/bundling
model stage ran because all packages failed extraction/reference eligibility.
The deployment is validated, but the requested three-stage demo is not ready.
No analyst decision has been recorded. See the presenter script for the
actual gate reasons and private-VM review command.

All validation checks pass for this continuation only when:
- [x] Core helper passes CLI/auth/build/ARM validation/what-if for both UAMI templates.
- [x] Full previews show only factory identity modification, credential creation
      and existing pipeline authentication/annotation changes.
- [x] Applicable Azure Policy assignments are inspected for this scope.
- [x] Targeted infrastructure tests pass and existing safeguards remain.
- [x] Corrected worker image-only refresh passes compilation/ARM validation and
      full what-if; no identity/RBAC/network/saved-job changes.

Do not treat the historical Friday deployment or its validation as proof of
this new UAMI path. The full demo remains incomplete until the new batch and
same-run SQL/review audit are verified.

November 11 validation evidence: both templates compile; 27 infrastructure/
conformance tests passed, including identity-preservation regression coverage.
The VM handoff PowerShell syntax check and mocked end-to-end parameter/preview
execution passed without Azure writes.
The initial CLI authorization failure was resolved by refreshed PIM sign-in.
Official validation completed and both approved UAMI deployments succeeded;
live readback verified all three ARM credential references, retained SI and
unchanged Blob linked service/saved-job image digests. Policy assignment listing
at the target RG including inherited scope returned an empty array.
No token, identity or RBAC bypass was used.

## Current Demo V2 scope

### Requested three-stage GPT workflow: cloud succeeded, SQL success reported

**Latest status: cloud succeeded; operator reports SQL verification succeeded.**
The operator built ACR run `cj10`, published digest
`sha256:19a722900c25882af2ef4d80f154fe6f682d7d58f238557a502f2829fecbe236`,
and deployed the v4 parameters. Read-only ARM inspection verified the exact
image/all22args, managed identity, registry identity, SQL target, model endpoint,
environment and Manual/retry0/timeout1800/concurrency1 settings. The operator
started `capex-demo-v2-sql-qfr1i2b` once; it SUCCEEDED at15:03:09Z,
workflow `friday-sql-gpt-contract-v4-20261105T150000Z`.
Logs show ten invoices/thirty lines, zero errors, thirty persisted tasks and
assessments, zero bundle groups/members, 22 actual GPT responses and one complete
SQL audit SHA256
`dfbcfcf6033808dec772d5ff6554d705052b827fd9e22d88799e39268c2d22da`.
Actual assessment distribution:7CapEx/2OpEx/21Review. No model group was proposed.

After receiving the run-specific `verify-friday-gpt-v4.sql` handoff, the
operator reported "It succeeded." Record final SQL verification as
operator-reported success; the assistant did not independently access private
SQL or observe the literal marker output. The verifier checks all thirty
model bundle decisions and raw-response/hash/task-link integrity and emits
`GPT_INVOICE_WORKFLOW_VERIFIED` when successful. Rehearsals use the frozen
read-only results, not another job execution. A dedicated five-grid query,
`sql/validation/rehearse_capex_sql_llm_workflow.sql`, is provided for practice;
it requires no rebuild, deployment, migration or model calls.
Formal deployment-skill validation status remains unchanged.

#### Historical v3 failure and v4 correction

Latest execution `capex-demo-v2-sql-fapkef6` used the verified `cjy` v3 digest
`sha256:89048b9a64c254d7448979bff53dac3bfb4387dbcdce0e0acef6b8dc6ca847b3`
and fresh workflow `friday-sql-gpt-accounting-v3-20261105T142200Z`.
It failed after twenty model responses on repair/exclusion consistency for
invoice JC2000A07465:5063. Logs confirm zero native task/assessment/group/member
commits and one immutable INCOMPLETE SQL audit; preserve all failed-run IDs.
The rejected flag/nature/recommendation tuple is not available from console
logs, so do not claim that it was specifically CapEx rather than Review.

Current code: accounting v4 enforces coherent model outputs, retains valid
expense-nature Review outcomes and allows one audited model regeneration per
invoice on validation error. A full-source local model test also exposed an
incomplete final bundling response (two eligible lines instead of all thirty).
Bundling v2 now supplies the full identity catalog, exact response length and
one audited regeneration. All model decisions remain model-authored; code
does not silently alter outputs or fall back to reference accounting.
119 focused tests pass. Successful audits have 21 accepted stage responses
and 21-32 actual paid calls, with rejected responses and validation feedback
retained. The native SQL validator enforces those bounds and accepted-raw-
response assessment linkage. No new migration is needed. A complete local
ten-source/thirty-line actual GPT-5.1 test succeeded: thirty task results,
thirty assessments and thirty per-line bundle decisions, zero groups, zero SQL
writes. There were 22 actual calls; a zero-value group in the first bundling
response was rejected and GPT corrected it on the single audited regeneration.
The test uses labeled local synthetic processing facts, not the private SQL
snapshot. The new handoff is `capex-sql-gpt-contract-v4-source.tar.gz`, with
fresh workflow `friday-sql-gpt-contract-v4-20261105T150000Z` in prepared
`sql-gpt-contract-v4-execution.parameters.json`. Its image remains a placeholder
until an authorized new build supplies a verified digest. Cloud deployment/
execution and private SQL readback remain blocked on the approved operator path.
Formal deployment validation is NOT retroactively marked complete.

#### Historical v2/v3 correction

Latest failure: corrected image `cjx` was deployed and verified, but execution
`capex-demo-v2-sql-qocrqf9`, workflow
`friday-sql-gpt-accounting-v2-20261105T140000Z`, failed after twenty responses.
Kimley-Horn line 3 was OPEX/OPEX_BY_NATURE with task RESOLVED and zero unit
cost, yet the model also returned bundlingEligible=true. Zero native task/
assessment/group rows committed; incomplete SQL audit retained.

The root-contract correction is `sql-llm-accounting-v3`: no model eligibility
boolean. Code derives the eligibility gate from actual model classification
and input facts, while preserving model recommendations/rationales unchanged
and retaining GPT's final cross-invoice grouping authority. 112 targeted tests
pass. A real-source ten-line Kimley smoke with labeled local synthetic
quantity/cost inputs reproduces line 3 as task 0007, OPEX_BY_NATURE, OPEX,
zero unit cost and NOT_ELIGIBLE; all three actual GPT calls succeeded, zero SQL
writes. This is not a full cloud snapshot replay.

Current handoff: `capex-sql-gpt-accounting-v3-source.tar.gz`, with fresh
`sql-gpt-accounting-v3-execution.parameters.json` and a new-build image
placeholder. No extra migration. Await authorized new build, deployment,
single execution and v3 SQL readback. Earlier attempts below are historical.

Latest execution: the operator deployed the verified `cjw` image and started
`capex-demo-v2-sql-bgenol3`. Logs confirm workflow
`friday-sql-gpt-workflow-20261105T024500Z` failed closed at accounting eligibility:
twenty real responses, zero committed native task/assessment/bundle rows, one
INCOMPLETE SQL evidence record. Do not retry this workflow or overwrite evidence.
Read-only ARM inspection before execution verified the image, all 22 arguments,
UAMI, registry identity, model endpoint, SQL target, environment, manual trigger,
zero retries and 1800-second timeout. Portal deployment completed, but this
plan is not retroactively marked Validated.

Accounting prompt v2 adds per-line hard eligibility limits and a constrained
schema, preserving fail-closed output validation. 112 targeted tests pass.
A genuine three-call Kimley-Horn source smoke completed ten task/assessment/
bundle decisions without SQL writes; this is not full cloud reconciliation.
The refreshed source archive is `capex-sql-gpt-accounting-v2-source.tar.gz`.
New parameters `sql-gpt-accounting-v2-execution.parameters.json` use a fresh
workflow/artifact set and require a verified NEW image digest before deployment.
No new SQL migration is required for this correction. Authorized rebuild,
Portal update/start and full native SQL readback remain pending.

The latest requirement supersedes advisory explanations: `--llm-workflow`
uses GPT-5.1 to suggest a task for every line, recommend actual CapEx/OpEx
assessments, and consider all invoices together for asset bundling.
Expected coverage is ten task calls, ten accounting calls, one cross-invoice
bundling call and thirty native rows in each of `task.TaskSuggestion`,
`capex.Assessment` and the new model table `capex.BundleDecision`.
Assessments set UsedLlm=1 and link to their corresponding task suggestions.
Valid proposals also populate candidate groups/members; human
`review.BundleDecision` approvals are deliberately untouched.

On November 5 the operator reported successful application of migrations
012 and 013 through the working SQL connection, then a successful shared-worker
build from the current source package. ACR run `cjw` published tag
`sql-20261105T133819Z-623efbcb`; operator-provided image evidence records
`cictaicusacr.azurecr.io/capex/demo-v2@sha256:b8d2fb5416818da0fff42ea196806b25e129bab1d74f802494e2f9e413655af0`
and `sqlCliHelpValidatedDuringBuild=true`. The prior local ACR denial was not bypassed.
Use fresh arguments and `validate_capex_sql_llm_workflow.sql`, not the
advisory validator (which intentionally requires deterministic accounting).
Original real-source gaps, unapproved synthetic processing context and native
threshold assumptions remain visible. Updated image publication is operator-reported;
Portal deployment validation, job configuration/start and native SQL readback
remain pending. No new native GPT decision rows are verified.
This plan is not marked Validated.

Latest local verification: 109 targeted regressions and CLI/syntax checks pass;
all thirteen orchestrator callers are signature-compatible. The first genuine
Bruegmann bundling smoke failed closed on ineligible members. The corrected
eligibility-catalog prompt then produced twelve valid no-group decisions in
one actual GPT call, reusing the actual prior accounting evidence; zero SQL
writes. This is not a full ten-invoice run. The current handoff archive is
`capex-sql-gpt-workflow-source.tar.gz`; planned execution parameters use
`--llm-workflow` and now pin the operator-reported published image digest.

The following advisory extension is historical and is not the current demo.

### Earlier advisory extension

The verified SQL run below was a zero-call reference rehearsal, not the requested
AI showcase. The opt-in SQL `--llm-showcase` extension uses candidate-bounded
model task suggestions over real source packages and separately captured advisory
accounting/bundle explanations; deterministic financial policy/math remain
authoritative. The user's SQL-output requirement adds migration 012 and immutable
`capex.LlmShowcaseRun` storage for the full prompts/responses and structured
accounting/bundling explanations, plus a matching Blob mirror. The baseline is
preserved. Migration application, a new image, endpoint configuration, fresh
workflow/artifact IDs and verified real cloud execution are still required.

Local evidence: 85 targeted regressions pass and all five SQL-output persistence
call sites are signature-compatible. SQL-output tests verify exact JSON persistence, long Unicode
responses, immutable retries, rollback, pre-call table/grant checks and retained
SQL outputs when the Blob mirror fails. Bicep compiles. Actual GPT-5.1
task and accounting/bundle advisory responses were captured against real
Bruegmann source/existing baseline evidence without SQL writes. The final task
smoke returns twelve Review outcomes when source/catalog ambiguity cannot safely
resolve a code. Candidate validation prevents arbitrary variant choices and
unrelated lower-ranked substitutes.

The new ACR attempt `sql-20261105T013610Z-e3e2e71f` was denied before scheduling
at `registries/listBuildSourceUploadUrl/action`. No new image exists. Local
operator handoff is prepared, but build, Portal update/start and ten-invoice
model-assisted reconciliation remain blocked on an authorized operator session.
The operator must apply `012_store_capex_llm_showcase_outputs.sql` and use the
refreshed SQL-output source archive. No new LLM output rows have been inserted
into the live database. The prior reference image/run remain unchanged.

### Latest live state: successful SQL execution

The user completed deployment through their approved Azure Portal session.
Live resource inspection confirmed `capex-demo-v2-sql` provisioning Succeeded,
the existing UAMI, correct SQL environment, manual execution and zero retries.
The CLI session remained unable to deploy/start jobs; no denied operation
was bypassed. The earlier CLI validation workflow was not completed and this
plan is not retroactively marked Validated.

Preflight `capex-demo-v2-sql-uxudg9w` and processing execution
`capex-demo-v2-sql-796qxrx` both succeeded. The latter ran workflow
`friday-sql-20261105T010058Z` against input digest
`9dfff2660420c24831190657cf9d8c540135e896f9cea42a3bf7188948539567`.
The Portal editor saved the verified immutable build tag rather than the
digest URI; its registry digest was independently rechecked before execution.

Durable Log Analytics evidence confirms ten invoices/thirty lines, 30 task
determinations, 30 assessments, 14 CapEx / 14 OpEx / 2 Review, one
USD 911.08 candidate bundle with eleven members, and zero workflow errors.
The runtime reports committed counts of 30 task rows, 30 assessments,
one group and eleven members. Full result identities and bundle sums were
reconciled locally; 29 related tests pass. At 20:18 Eastern on November 4,
the user ran `sql/validation/validate_capex_sql_demo_run.sql` in the working
SQL connection and reported `SQL_DEMO_RUN_VERIFIED` for this workflow.
Independent operator readback therefore reconciled all thirty task and
assessment rows, 14/14/2 recommendations and the eleven-member candidate
bundle. The output explicitly identifies the unapproved synthetic reference
mode and zero LLM calls; this is not a production-policy or model demo.

The original source fixture was not reset/reloaded. No LLM calls, legacy
event publication, approvals or ERP handoff occurred. The two unresolved
nature-rule recommendations remain Review intentionally. The bundle remains
below its USD 1000 demo threshold; it is not an approved capitalized asset.
The saved execution ID and create-only artifacts are already used:
do not run the unchanged job again.

The following earlier checkpoints record history, not the latest live state.

### Expanded SQL rehearsal update

The current target is ten SQL-staged invoices/thirty lines, not the historical
three-package artifact request below. The operator reported all source and
synthetic-reference prerequisite checks PASS and confirmed migration 011 with
`SQL_DEMO_INPUT_READ_ACCESS_GRANTED`.

Use `infra/container-apps/capex-demo-v2-sql-job.bicep` to add one manual job,
`capex-demo-v2-sql`, in the same approved environment, registry and identity.
No existing job is changed. Its command is `capex-demo-v2-sql`, with explicit
read-only snapshot arguments initially. It has no model endpoint or LLM calls.
The older artifact-runner template and model-assisted configuration remain
separate historical paths.

The SQL preflight writes only a new private Blob snapshot. It must report
ten invoices/thirty lines and retain `inputSha256` before any decision
processing or SQL result writes. Later execution requires that reviewed
digest and fresh workflow/artifact identifiers. It does not publish legacy
events, mark packages READY, or populate approvals.

Current code verification: the repaired source workbook passed the complete
294-test CapEx suite; the latest ACR/SQL checks passed 36 targeted tests.
The SQL runner does not regenerate or reload source files.

Live SQL runtime deployment and execution are still pending. Revalidate
current ARM permissions; the historical authorization failures below are
not evidence of current access. Registry endpoint returned HTTP 401
(reachable, authentication required); both existing private ACR agent pools
have zero instances. Do not scale unrelated pools or enable public access.

#### Current SQL validation proof (2026-11-04)

Cloud-build route approved by the user on November 4: reuse the existing
`fuelbuildpool` for one temporary worker, then return it to its original
count zero when no other build activity is present. Use
`tools/Build-Push-CapexSqlAcr.ps1`; no local Docker, new pool, firewall change,
or public access is required. Upload only the staged source allowlist,
queue before allocating capacity, validate SQL CLI help during the build,
and retain the actual ACR run/digest and cleanup evidence. This build
authorization does not mark the job deployment Validated or authorize SQL
workflow execution.

| Check | Result |
|---|---|
| Azure CLI authentication | PASS |
| SQL-specific Bicep compilation | PASS |
| ARM target validation with inherited organizational tags | PASS |
| Exact what-if | Previous session reported one Create; current deployment recheck is BLOCKED by `Microsoft.Resources/deployments/whatIf/action` authorization |
| Compiled job/preflight contract | Manual, one replica, zero retries, SQL command, 10/30 expectations, no execution/persistence flags or model endpoint |
| Authenticated registry data request | PASS after the user enabled registry public network access / default Allow; repository access and pushed manifest digest verified |
| Proposed snapshot existence check | BLOCKED by storage network rules |
| Source-only ACR upload and structured run submission | PASS; accepted as `cju` through ARM, without local Docker or registry public access |
| Image build/entrypoint verification | PASS; shared-worker run `cjv` succeeded, pushed digest independently verified, non-root SQL CLI help captured in raw build log |
| Deployment or SQL workflow execution | NOT STARTED |

Core validation used the azure-validate Bicep helper with the SQL-specific
template and session-local preflight parameters. Its text change counter
reported two Create mentions; a subsequent structured what-if confirmed
exactly one resource creation. No existing jobs are affected.

The template reuses the approved UAMI and existing data-role assignments;
it creates no roles or secrets. Registry pull and Blob write permissions
remain runtime verification requirements. The operator confirmed SQL
migration 011. Do not mark the overall plan Validated or deploy until an
approved ACR runner builds the updated image and remaining checks pass.
The image build is now complete; deployment/readiness checks remain.
No firewall changes were made by the assistant. The earlier private cloud-build attempt
requested one worker, but Azure rolled capacity back to zero with pool state
`Failed`; a count-zero recovery operation was then requested.

That private worker allocation failed at 2026-11-04 20:46 UTC with provider code
`Runtime failure` and message `Service request failed. Status: 200`.
The original activity correlation ID is
`0b5bb4b2-5eb9-4ad5-9034-143a549b0093`. This is a pool provisioning failure,
not evidence of a source/CLI/SQL failure. Earlier submission diagnostics
`cjs` and `cjt` were also canceled before worker allocation.

Alternate pool `fuelbuildpool2` reports count zero / `Succeeded`, but run
`cjg` remains marked `Running` since October 27. Do not cancel that other
run or resize its pool without owner authorization. The current safe
private-pool follow-up is to have the Circle K platform owner repair
`fuelbuildpool`, or confirm authority to resolve `cjg` before using
`fuelbuildpool2`. The zero-worker recovery remains `Creating` in Azure;
local CLI monitoring was stopped after the prolonged provider operation.
Both pools report count zero. No other run or pool was canceled/deleted.
The build script and 36 targeted tests cover source-upload failures, ARM
submission failures, automatic zero-count rollback, run cancellation,
shared-work protection, approved shared-worker access and raw UTF-8 logs.

#### Successful shared-worker image handoff

After the user changed ACR networking, read-only verification confirmed
`publicNetworkAccess: Enabled` and `networkRuleSet.defaultAction: Allow`.
The assistant did not make, revert or expand those network changes.
The approved source-only image was then built on Azure shared workers:

- Run: `cjv`, `Succeeded` on November 4.
- Tag: `cictaicusacr.azurecr.io/capex/demo-v2:sql-20261104T211338Z-f44052d0`.
- Digest: `sha256:e20cd46e6b97abe1793b2d8a0a9851bd89e1c7a74af16c642494c56a5f0d6456`.
- Build log: step 11 executed `capex-demo-v2-sql --help` as user `capex`;
  build and push both marked successful.
- Digest verified independently against the pushed ACR manifest.
- Initial CLI log rendering hit a Windows character-encoding error;
  raw logs were recovered directly through ARM's log SAS API. The script
  now uses that byte-preserving download path.
- Session-local SQL preflight parameters now pin this digest, not a planned
  tag. The job still explicitly selects the SQL command.

No Container Apps deployment/start, SQL snapshot, workflow processing,
decision writes or model calls occurred in this build step. The subsequent
deployment validation is blocked as recorded in Section 7; do not mark the
overall deployment Validated until the remaining required checks complete.

### Goal and approval

Add the direct CapEx Demo V2 finite batch to the existing Circle K CICT
sandbox so CICT-240 through CICT-242 can be validated and demonstrated.
This is a small development/demo workload. The user asked to complete all
remaining demo subtasks and previously approved the existing subscription,
resource group, Central US environment, and managed identity.

### Azure context

| Attribute | Value |
|---|---|
| Classification | Development / client demo |
| Scale | Small; one manual job execution at a time |
| Budget | Cost-optimized; manual scale-to-zero job |
| Subscription | NA AI Dev/Test (`0451df15-250e-42f5-b15c-f19a9bb9c21a`) |
| Resource group | `cict-aisandbox-cus-rg` |
| Location | Central US |

The Azure CLI context and target tenant were reconfirmed on 2026-11-04.

### Components and recipe

| Component | Type | Technology | Path |
|---|---|---|---|
| Demo V2 batch | Worker | Python 3.12 / LangChain / ODBC | `autarch/capex/demo_v2_job.py` |
| Batch image | Container | Debian slim / ODBC Driver 18 | `Dockerfile.capex-v2` |
| Job definition | Infrastructure | Standalone Bicep | `infra/container-apps/capex-demo-v2-job.bicep` |
| Assessment store | Data | Azure SQL migration 007 | `sql/migrations/007_create_capex_assessment_store.sql` |

**Selected recipe:** Standalone Bicep. This adds one manual Container Apps
Job to existing infrastructure and does not create a new environment,
registry, storage account, SQL server, model deployment, or identity.

### Service mapping

| Component | Azure service | Existing/new |
|---|---|---|
| Finite workflow worker | Azure Container Apps Job | New job in existing environment |
| Runtime image | Azure Container Registry | Existing registry; new immutable image tag |
| Normalized/reference/result artifacts | Azure Blob Storage | Existing account/container; new blobs |
| Task, assessment, bundle evidence | Azure SQL Database | Existing database; additive migration 007 |
| Governed task interpretation | Foundry OpenAI `gpt-5.1` | Existing deployment |
| Secretless authentication | User-assigned managed identity | Existing identity |

The V2 path does not use Service Bus, Azure Functions, Microsoft Agent
Framework, or a hosted Foundry agent.

### Provisioning-limit evidence

| Resource type | New | Total after deployment | Limit/quota | Evidence |
|---|---:|---:|---:|---|
| `Microsoft.App/managedEnvironments` | 0 | 1 | 50 | `az quota`: 1 used, 49 available |
| `Microsoft.App/jobs` | 1 | 8 | Covered by existing environment and available SandboxCores | Azure resource inventory |
| Container Apps SandboxCores | <= 1 CPU active | <= 1 additional active CPU | 200 | `az quota`: 0 used, 200 available |

Quota was checked with the Azure quota CLI for `Microsoft.App` in
`centralus` on 2026-11-04. No new fixed-capacity PaaS resources are
provisioned.

### Security and operational constraints

- Use UAMI `cict-ai-cus-capex-id`; no stored keys or connection strings.
- Use managed-identity ACR pull, Blob access, SQL access, and direct model
  access.
- The identity must retain `Cognitive Services OpenAI User`.
- The job has no ingress and uses a manual trigger, one replica, and a
  30-minute timeout.
- Synthetic data is rejected unless the request explicitly opts in and
  both the rule set and tracked synthetic-input register are supplied.
- Blob output uses create-only semantics so a run cannot overwrite prior
  evidence.
- SQL migration 007 is additive. Human decisions remain separate from
  immutable AI-original evidence.

### Current execution checklist

- [x] User approved completion of the remaining Demo V2 subtasks.
- [x] Existing subscription, resource group, location, and identity confirmed.
- [x] Container Apps quota/capacity checked.
- [x] Direct batch, image, and Bicep generated.
- [x] Bicep compiled.
- [x] Focused orchestration and three-invoice acceptance tests passed.
- [x] Complete CapEx suite passed (242 tests).
- [ ] Azure ARM validation and what-if completed.
- [ ] Migration 007 applied to live Azure SQL.
- [ ] Immutable container image built and pushed.
- [ ] Blob inputs staged.
- [ ] Container Apps Job deployed and executed.
- [ ] Blob result, SQL rows, and execution logs reconciled.

### All validation checks pass

The expanded SQL job must independently complete the following checks before
deployment; the historical artifact-runner results do not satisfy them:

- [ ] Bicep recipe step 1: run the official core validation helper with the
  SQL Bicep template and digest-pinned preflight parameters (CLI, auth,
  compile, ARM validate, what-if).
- [x] Bicep recipe step 2: optional lint is covered by compilation diagnostics.
- [x] Bicep recipe step 3: retrieve/review assigned Azure Policies and confirm
  the target region, resource type and inherited tags satisfy them.
- [ ] SQL job core validation: CLI/authentication, Bicep compilation, ARM
  validation and what-if using the SQL-specific parameters.
- [ ] SQL job policy validation, including inherited organizational tags.
- [ ] Updated image build and verification of the SQL CLI entrypoint.
- [ ] Static identity review: existing UAMI, registry pull, Blob snapshot
  access and operator-reported SQL grants; no new role assignments.
- [ ] Record current validation proof and resolve all errors before deployment.

- [ ] Core validation
  - [x] Azure CLI installed and authenticated.
  - [x] Bicep template compiles.
  - [ ] ARM resource-group validation passes. Blocked by caller permission.
  - [ ] ARM what-if reports no destructive changes. Blocked by caller permission.
- [x] Focused Python tests and three-invoice acceptance validation pass.
- [x] Installed `capex-demo-v2` entrypoint imports and displays CLI help.
- [ ] Container image build. Docker is unavailable on the current workstation;
  use the documented ACR build from an authorized operator account.
- [x] Azure Policy reviewed: Central US is allowed and the job supplies all
  five required organizational tags.
- [x] Static managed-identity design uses no secrets and least-privilege
  resource scopes; live role verification remains a deployment check.

### Current validation proof and blockers

- ARM validation returned `AuthorizationFailed` for
  `Microsoft.Resources/deployments/validate/action`.
- ARM what-if returned `AuthorizationFailed` for
  `Microsoft.Resources/deployments/whatIf/action`.
- The current user has Blob data-plane and direct model access but no
  resource-group deployment role.
- The UAMI was verified with `AcrPull`, `Storage Blob Data Contributor`, and
  `Cognitive Services OpenAI User`.
- Direct Azure SQL connectivity from the current workstation timed out, so
  migration 007 was not applied and no live SQL persistence claim is made.
- Because validation did not pass, no Azure deployment was attempted.

---

## Legacy V1 deployment record

The remainder of this document preserves the earlier Function and Service
Bus deployment evidence. It is not the execution architecture for Demo V2.

## Legacy objective

Deploy and prove the customer-demo path:

`InvoiceReady -> Service Bus subscription -> Azure Function -> Microsoft Foundry model -> task.TaskSuggestion`

The deployment creates governed TaskMaster reference data, aligns durable line-level TaskSuggestion persistence, provisions the dedicated Service Bus consumer subscription, grants the existing CapEx managed identity model invocation access, deploys the Function infrastructure and code package, and validates an end-to-end invoice result.

## Source baseline

The deployment uses these pushed source increments:

- `9ea8627` - governed TaskMaster schema, published view, and deterministic US seed.
- `e7db342` - transactional, line-level TaskSuggestion persistence.
- `cd8a4a1` - managed-identity Foundry task determination.
- `c66dc72` - dedicated subscription and deployable Function package.
- `b737b0f` - Azure SQL-compatible TaskSuggestion constraint migration.

The deployment must use the current `dev_rachael_phillips` branch head containing these commits.

## Azure target

- Tenant ID: `19da1f3c-d958-44ea-850d-195c1502525c`
- Subscription: `NA AI Dev/Test`
- Subscription ID: `0451df15-250e-42f5-b15c-f19a9bb9c21a`
- Resource group: `cict-aisandbox-cus-rg`
- Region: `Central US`

### Existing resources

- Service Bus namespace: `cict-ai-cus-bus`
- InvoiceReady topic: `capex-invoice-ready-v1`
- Storage account: `cictaicusst`
- Dedicated Function host storage: `cictaicusfuncst`
- Blob container: `landing`
- SQL server: `cict-ai-cus-sql.database.windows.net`
- SQL database: `cict-ai-cus-sqldb`
- Foundry account: `cict-ai-cus-foundry`
- Foundry project: `proj-cict-ai`
- Foundry endpoint: `https://cict-ai-cus-foundry.openai.azure.com/`
- Model deployment: `gpt-5.1`
- CapEx UAMI: `cict-ai-cus-capex-id`
- UAMI client ID: `562512ef-d515-428a-8df5-6c4c589812ef`
- UAMI principal ID: `cf7d7929-5beb-426b-bd19-493c5c0c506d`

### Resources introduced or changed

- Create `ref.TaskMaster`.
- Create `pub.v1_TaskMaster`.
- Load the governed 761-row US TaskMaster snapshot once.
- Align `task.TaskSuggestion` for line-level, replay-safe results.
- Create subscription `invoice-agent-invocation` under topic `capex-invoice-ready-v1`.
- Add `Cognitive Services OpenAI User` for the CapEx UAMI at the Foundry account scope.
- Update Function App `cict-ai-cus-func`.
- Deploy the deterministic Function ZIP package.

## Governed data contract

The authoritative TaskMaster source is:

- Workbook: `examples/data/capex/Task_Type_Export_9_6_2026.xlsx`
- Worksheet: `US Task Type`
- Region: `US`
- Expected published rows: `761`
- Expected unique active task codes: `761`
- Source SHA-256: `CC41B492A5DE454EFD7405066EF1EAA6CDE1FF050C8E71ED180831197B6EBA13`

The workbook is imported once for this demo. Runtime Function invocations query the published SQL view; they do not reimport the workbook.

## Deployment artifacts

### SQL

Apply in this exact order:

1. `sql/migrations/005_create_task_master.sql`
2. `sql/data/005_seed_us_task_master.sql`
3. `sql/migrations/006_align_task_suggestion.sql`

All scripts must run with stop-on-error behavior. Do not continue after a failed SQL batch.

### Service Bus

Deploy:

- `infra/service-bus/invoice-ready-service-bus.bicep`

Expected subscription configuration:

- Name: `invoice-agent-invocation`
- Status: Active
- Lock duration: 5 minutes
- Maximum delivery count: 10
- Dead-letter on message expiration: Enabled
- Dead-letter on filter evaluation exception: Enabled
- Default message TTL: 14 days
- Sessions: Disabled

The existing topic duplicate-detection and ordering settings must remain unchanged.

### RBAC

Deploy:

- `infra/rbac/capex-managed-identity-roles.bicep`

Required model role:

- Role: `Cognitive Services OpenAI User`
- Role definition ID: `5e0bd9bd-7b93-4f28-af87-19fc36ad61bd`
- Principal: `cict-ai-cus-capex-id`
- Scope: `cict-ai-cus-foundry`

Existing Blob and Service Bus sender/receiver role declarations must remain intact.

### Function infrastructure

Deploy:

- `infra/function-apps/capex-invoice-agent-invocation.bicep`

Required runtime configuration:

- User-assigned identity: `cict-ai-cus-capex-id`
- Dedicated host storage: `cictaicusfuncst`
- Identity-based `AzureWebJobsStorage` using the approved UAMI
- Service Bus identity connection prefix: `ServiceBusConnection`
- Service Bus namespace: `cict-ai-cus-bus.servicebus.windows.net`
- Topic: `capex-invoice-ready-v1`
- Subscription: `invoice-agent-invocation`
- Blob account URL derived from the target Azure environment
- SQL hostname derived from the target Azure environment
- Foundry endpoint: `https://cict-ai-cus-foundry.openai.azure.com/`
- Foundry deployment: `gpt-5.1`
- TaskMaster region: `US`
- TaskMaster SHA-256: governed workbook hash
- Prompt version: `task-determination-v1`
- No Foundry API key or secret setting

### Function code

Build with:

- `tools/build_capex_function_package.py`

Expected artifact:

- `dist/capex-invoice-agent-invocation.zip`

The package must contain:

- `function_app.py`
- `host.json`
- `requirements.txt`
- tracked `autarch` runtime source

The package must not contain:

- `local.settings.json`
- Python bytecode
- `__pycache__`
- credentials or API keys

Record the package SHA-256 before deployment.


## Validation workflow checklist

- [x] Core validation: Azure CLI, authentication, Bicep build,
  ARM validation, and ARM what-if.
- [x] Complete CapEx test suite passes.
- [x] Function deployment package builds and passes content checks.
- [x] Azure Policy impact is reviewed.
- [x] Static managed-identity role assignments are verified.
- [x] Validation commands and results are recorded as proof.
- [x] All validation failures are resolved.
- [x] Plan status is changed from Approved to Validated only after
  every check passes.

## Section 7: Validation Proof

### November 23 verified regional E2E and real HTML publication

- Approved run `2cb29837-80f9-427e-beb8-b0bfca9a89bb` finished Succeeded.
  Live published digest is `cj1v`; image/blob/model/job roles were read back.
- Independent private verifier `capex-task-determination-proof-st4vbw6`
  checked original hashes for all 60 files, seven excluded workbook records,
  all 17 packages/28 lines, native SQL counts and exact run/package/invoice/line
  suggestion links, and recorded workflow/snapshot/HTML hash equality.
- Persisted: 28 assessments, 17 task suggestions, 11 asset-class suggestions,
  17 analyst-review documents and one review import. No reference exceptions.
- Real report:
  `https://cictaicusst.blob.core.windows.net/landing/capex/output/html/2cb29837-80f9-427e-beb8-b0bfca9a89bb/review.html`.
  SHA-256 `ee199a15ab1a0f80b96b0662cb639f153e217ea623b5ac6912ada4db1972ec86`.
  Exact bytes were recovered for browser verification; twelve region/category/
  bundling filter cases passed and all 28 lines were restored.
- Honest unresolved outcomes: two ambiguous descriptions await classification;
  zero recorded bundle groups, 17 allocation reviews and 18 keyword signals.
  No unsupported category, financial group, approval or ERP posting was invented.

### November 23 bounded EU catalog correction cj1v

- Shared immutable build `cj1v`, digest
  `537aa38b77997e487c2404ea86cd818dd228d7d3474208634cdf09c4000fee63`.
  All 119 current/staged/packaged hashes match; installed build smoke checks pass.
- The full affected EU/ADF/intake/Canadian/HTML/bundling/resilience selection:
  172 tests pass, with the two existing warning categories unchanged.
- The exact original rejected response chose EV class `800` for generic
  `Electrical Installation`, without EV evidence. Private worker
  `capex-task-determination-proof-npd4jl2` replayed that response, verified the
  original catalog hash, preserved its validation error, and made one live
  correction request on this image. Corrected result is explicit Review/null,
  not a substituted code. Two audit calls, one new model request, zero SQL writes.
- Official core validation passes CLI/auth/Bicep/ARM/what-if for the new digest.
  Machine-readable `regional-cj1v-what-if.json` has exactly one existing
  pipeline Modify; zero resource Creates/Deletes and no network/RBAC/job changes.
- Existing inherited policy and identity requirements remain unchanged.
  Central US is allowed, tags are preserved, and the previous publication's
  live readback confirmed Blob Data Contributor/OpenAI User/ACR Pull/job roles.
- No completed E2E SQL commit or final HTML is claimed by this candidate proof.
- The official validation workflow authorized this candidate's Validated status
  after proof recording and resolution of all checks.

### November 23 source context and catalog label recovery cj1u

- `tools/Build-Push-CapexAdfAcr.ps1 -AgentPool shared` built `cj1u`, digest
  `34a9cc34158ec3ca25f29a32ba43a387bee95a9eaef9242db81c46f2e0a98932`.
  All 119 current/staged/packaged hashes match; installed CLI/PDF/ODBC/HTML smoke checks pass.
- The affected extraction/intake/Canadian/HTML/bundling/resilience selection passes
  154 tests. The v9 extraction integration selection was rerun after the prompt change:
  38 tests pass.
- Private worker `capex-task-determination-proof-sq9n6bo` replayed the latest
  failed run's original response against its SHA-verified original FERTB8 PDF.
  Actual v9 image result: three charges, EUR 2,157, two cited context notes,
  zero validation errors, zero new model calls and zero SQL writes.
- Original retrieval prompt readback proves the corrupted `R&M` dash uniquely
  matches the supplied catalog's en-dash label; no catalog or task code was substituted.
- Official `validate-deployment.ps1 -Scope group` passes CLI/auth/Bicep/ARM/what-if.
  `az deployment group what-if --no-pretty-print` produces
  `regional-cj1u-what-if.json`: exactly one pipeline Modify, zero Creates/Deletes.
  The helper's text occurrence counters are not resource change counts.
- Azure MCP returns eight inherited policy assignments. Authoritative location
  parameters include `centralus`; existing tags and resource scope are unchanged.
  Static Bicep review retains the existing approved UAMI and data-plane requirements;
  no new roles, networks or saved-job definitions are introduced.
- This is candidate validation evidence, not a completed E2E SQL/HTML run.
- The official workflow completed proof recording and error resolution and
  authorized this candidate's `Validated` status after all checks passed.

### November 23 bounded provider recovery cj1t, 19:42 UTC

- Shared build `cj1t` pins
  `398bcbf2c80775a6d2b9392accd8545b1c523f67f20d6b0d9ab0aee86af5c7c4`.
  All 119 packaged-source hashes match current bytes; installed build smoke checks pass.
- 116 extraction/intake/HTML/bundling/resilience tests pass, including recovery
  from a first HTTP 500 without altering source-validation behavior.
- The extraction boundary and original-source processing are identical to
  the source-proven cj1s image. Only the ADF entry-point provider wrapper changes.
- Official CLI/auth/Bicep/ARM/what-if helper passes for this digest.
  Structured `regional-cj1t-what-if.json` shows only one actual Modify, the
  existing intake pipeline; no creates, deletions or RBAC/network/job changes.
- Inherited policy listing is empty. Static roles are unchanged and existing
  live roles were verified after the previous pipeline-only publication.
- Official proof recording and resolution are complete, and the workflow
  authorized the current candidate's Validated status. The failed cj1s full run is not
  completion evidence and wrote no E2E results before its extraction failure.

### November 23 source-grounded extraction and supporting-file candidate cj1s, 19:30 UTC

- Immutable shared build `cj1s`:
  `b8af89444802a6178c04d4e9a6d784ad69aeecf0e954b080c0feb25011650530`.
  All 119 packaged-source hashes match the current repository bytes.
  Installed PDF/ODBC/HTML/CLI build smoke checks pass.
- Ninety targeted extraction/intake/HTML/distribution-bundling tests pass.
  Native note references require exact complete original PDF text lines;
  unsupported notes and ambiguous monetary representations remain unresolved.
- The approved private worker `capex-task-determination-proof-4qk2y4e`
  replayed recorded real v8 responses against the original source on this image.
  It verified 60 original files, 17 packages and seven excluded ledger records.
  FERTB8 has exactly three charges (1573, 325, 259 EUR), original invoice 20294,
  no vendor article numbers used as tasks, and cited unpriced software context.
  Blocking reasons are empty; model calls and SQL writes in this replay are zero.
  This is a source-level proof, not a completed E2E result.
- Official `azure-validate` core helper passed CLI/auth/Bicep/ARM validation/
  what-if using the cj1s digest and `regional-e2e-adf.parameters.json`.
  Structured `regional-cj1s-what-if.json` shows one Modify, the existing intake
  pipeline only; dataset and credential are NoChange. Text occurrence counters
  are not actual resource create/delete counts. No infrastructure is deleted.
- Inherited policy listing at the approved resource-group scope is empty.
  Static role review confirms no new assignments, identities or scopes.
  Saved proof-job definition, source data, networking and permissions are unchanged.
- Official workflow completed proof recording and resolution with no remaining
  failures, and explicitly authorized the current candidate's Validated status.

### November 23 PDF schema correction cj1p

- Official validation workflow restarted for digest
  `a9d1760933f0070be2e030c86b0c7a7187afca1833b2bc761861b13994c7ca79`.
  Shared core helper passes CLI/auth/Bicep build/ARM validate/what-if using
  the existing group/template and digest-pinned parameters.
- Structured change review shows one Modify: existing intake pipeline only.
  No resource create/delete, source mutation, role/network or saved-job change.
  Existing policy, region, tags and live-role proof remain applicable.
- Shared ACR cj1p passes installed HTML/ODBC/PDF/CLI smoke checks. All 119
  allowlisted inputs were regular, current-source-hash-matched staged files.
- Seventy targeted extraction/worker/review-HTML/distribution tests pass.
  They prove invalid first responses remain audited, the single retry reads
  original PDF evidence, permanently invalid schema stops without completion,
  and no financial coercion or success-shaped fallback was introduced.
- Integrated-browser component check of the current template passed all five
  supporting-flag filters, bundle-review count and region filters against its
  ten-row MOCK snapshot; no browser error. This is not real E2E output.
- The prior full run failed at extraction schema validation and produced no
  verified final HTML. A new real run remains required for acceptance.
- Incremental publication `capex-pdf-schema-cj1p` succeeded at
  2026-11-23T18:36:05Z. Live digest readback passed. Fresh processing run:
  `07f61fca-49ed-4930-ae38-3b15ad68daf5`; final acceptance is pending.

### November 23 actual-export continuation cj1n, 18:14 UTC

- Official `azure-validate` workflow restarted for cj1n. Shared
  `validate-deployment.ps1 -Scope group -ResourceGroup cict-aisandbox-cus-rg`
  passed CLI/auth/Bicep build/ARM validate/what-if using the existing
  `capex-existing-demo.bicep` and digest-pinned session parameters.
- Structured what-if in `regional-cj1n-what-if.json` modifies only the existing
  `pl_capex_intake_check` pipeline. Dataset already has the desired settings.
  No actual create/delete, network, RBAC, saved-job or source-data change.
  Text occurrence counters are not actual resource-change counts.
- Shared ACR build cj1n succeeded with 119 regular, source-hash-matched inputs.
  Immutable image:
  `cictaicusacr.azurecr.io/capex/demo-v2-adf@sha256:258ea94a67a2666ab2219e9785320ce6adb5b703e66b48b120385d98e6d036dd`.
  Installed HTML/CLI/ODBC/PDF build smoke checks pass.
- Final affected regression selection passes 353 tests: 59 intake/normalizer/
  adapter plus 294 Canadian/ADF/SQL/policy/HTML/native-task/distribution tests.
  Existing Pydantic deprecation and mock serializer warnings are unchanged.
  Pylance finds no persistence diagnostics; all ten ABBYY parser call sites
  remain compatible. Editor unresolved dependencies remain separate from the
  tested runtime/build environment.
- Private execution `capex-task-determination-proof-k5puunb` succeeded.
  Real inputs normalize to 11 sources, 17 packages, 28 invoice lines:
  9 European, 4 Canadian and 4 US packages. Four Canadian packages are CSV-only.
  Original JSON/page JPG/CSV/PDF/XLSX bytes are preserved; repeated positions
  remain explicit review evidence. SQL foreign-key/Nuvolo preflight passes,
  with no model calls or SQL writes.
- Live UAMI role readback confirms existing AcrPull, landing Blob Data
  Contributor, OpenAI User and job execution rights. No grants were changed.
  Inherited policy/region/tag constraints are unchanged and ARM validation
  passes; the change creates no additional Azure resource type.
- Acceptance still requires a successful actual ADF/model/SQL execution and
  reconciliation of its stored HTML. Preflight is not the final E2E result.
- Incremental publication `capex-regional-intake-cj1n` succeeded at
  2026-11-23T18:17:29Z. Live pipeline readback confirms the digest, recursive
  folder gate, regional intake, governed SQL, distributions, HTML and approved
  credential. Full ADF run `959a2a57-15f9-409c-82e2-84573ea288ab` was started;
  completion/HTML acceptance remain pending.

### November 23 regional E2E/HTML candidate

- Executed the official `azure-validate` core PowerShell helper with
  `-Scope group -ResourceGroup cict-aisandbox-cus-rg
  -Subscription 0451df15-250e-42f5-b15c-f19a9bb9c21a
  -Template .\infra\data-factory\capex-existing-demo.bicep` and session-local
  `regional-e2e-adf.parameters.json`: all five checks PASS.
- Executed structured `az deployment group what-if --no-pretty-print` with
  those same inputs: exactly two existing ADF resources Modify, zero resources
  Create/Delete. Saved `regional-e2e-what-if.json` and both before snapshots.
- Built `Build-Push-CapexAdfAcr.ps1 -AgentPool shared` from 119 hash-verified
  allowlisted regular-file copies. ACR `cj1g` succeeded; HTML/ODBC/PDF/CLI
  smoke checks PASS. Current source hashes still match the manifest.
- Executed the affected Python tests: 337 PASS. ADF infrastructure selection:
  26 PASS, one previously documented unrelated verifier test deselected.
- Retrieved Azure MCP and CLI policy assignments; allowed location/tag
  constraints are preserved. Reviewed existing UAMI/data roles statically;
  this continuation changes no RBAC/network/saved-job resources.
- Candidate `487797c80ee01177cadeff949c168cfc36259da3c90265076d70129a5188c00a`
  is validated for publication. A successful actual E2E execution and stored
  run-specific HTML are separate acceptance steps, not yet claimed here.

### November 12 USD reporting policy and F27 budget conversions

- **Accepted current release:** image-only deployment `capex-usd-budget-cj1f`
  succeeded. Exact live readback confirms only the new digest in the existing
  pipeline; saved job is unchanged. Existing UAMI job-start role was confirmed
  again after publication. No network/RBAC changes or historical rewrites.
- Fresh ADF run `d2338474-deb4-11f1-9bee-ac00f903ed42` and named worker
  `capex-task-determination-proof-4rznasm` succeeded. Independent read-only
  execution `capex-task-determination-proof-ouxnqdz` also succeeded, executing
  both repository SQL verifier/presenter scripts and independent Decimal/SQL
  reconciliation of every preserved and converted amount and provenance JSON.
- Actual accepted scope: four original source hashes, ten invoices, 29 lines,
  21 NA task rows, eight EU asset rows, 29 assessments and 29 line-amount rows.
  Fifteen NA task codes and six EU asset classes resolve; every selected NA
  label equals TaskMaster.description. Ten review documents and one handoff
  reconcile. Twenty-one USD identity, seven DKK and one EUR conversion match
  the approved F27 snapshot. Actual example: DKK 38014.39 -> USD 5922.6419620000.
- All 29 recommendations remain REVIEW; there are no CAPEX/OPEX recommendations,
  no primary outcome categories, no repair/ARO flags and no bundle decisions/groups.
  All lines were screened. Assessment basis/project/site evidence remains absent;
  no human approval or ERP writes occurred. Do not imply complete automated
  capitalization or project-exception eligibility.
- Final evidence: `usd-final-adf-*`, `usd-final-verifier-*` and
  `usd-final-acceptance-summary.json` in the session files directory.
- cj1e publication and ADF run `c2e78bd2-deb1-11f1-b242-ac00f903ed42`
  succeeded, but independent SQL monetary acceptance found two zero-value Kimley
  lines encoded as JSON string `0E-10`, which SQL decimal conversion rejects.
  The source/ledger zero values themselves are preserved. Do not rewrite this
  historical run or call it accepted. Two failing zero/tiny-value serialization
  regressions reproduce the boundary defect. The candidate correction emits
  exact fixed-point JSON strings without changing Decimal values or rounding.
  Rebuild, repeat official validation and run a new workflow before acceptance.
- Corrected ACR build `cj1f` succeeded with immutable digest
  `35fc7cbff7b0bee8974a20566c957c0482cc34f6f25d1d552d1c370461c182db`.
  The expanded 157-test selection and explicit-interpreter Pyright pass.
  Official core helper passes again with `usd-fix-adf.parameters.json`;
  exact structured comparison again verifies an image-only pipeline change.
  Candidate execution `capex-task-determination-proof-74c7sut` confirms fixed-point
  zero JSON in the actual image, the unchanged approved policy/rate hash and
  all required SQL permissions. Existing 29 monetary rows are retained.
  Static identity and policy review are unchanged; no role/network additions.
  This is the current candidate validation proof; cj1e remains historical.
- Current CLI subscription/tenant match the existing NA AI Dev/Test target,
  subscription `0451df15-250e-42f5-b15c-f19a9bb9c21a`; existing RG is Central US.
  The user authorizes publication and a fresh run. Confirmation forms were
  unavailable; retain the explicitly established existing subscription/location.
- 155 targeted policy, SQL persistence, ADF worker/integration/handoff and SQL
  asset regressions passed. Explicit `.venv314` production Pyright: zero errors,
  warnings or information diagnostics.
- Unchanged `Build-Push-CapexAdfAcr.ps1` built ACR run `cj1e` successfully from
  hash-checked allowlisted ordinary-file staging outside OneDrive. Docker smoke
  checks passed. Candidate immutable image digest:
  `9c2c953ab41f11194365b7e0676cf6f231299b58968700f8cb954d6cb4084860`.
- Candidate read-only execution `capex-task-determination-proof-lvwvezw`
  succeeded. It independently confirmed one active Global USD expenditure policy,
  1000/300/30000 thresholds, policy date 2026-04-27, ten exact approved F27 rates,
  inclusive rate dates 2026-04-27 through 2027-04-25, approval provenance and all
  runtime permissions including SELECT/INSERT on capex.InvoiceLineAmount.
  The table had zero rows before the run. No application writes occurred.
  Live reference hash:
  `b9218dd150b20476fe3d4b87178b304521c072a0056f613a56e0bd7176e29a82`.
- Official `azure-validate` core helper passed CLI/authentication, Bicep compile,
  ARM validation and what-if with `usd-adf.bicep` / `usd-adf.parameters.json`.
  Existing `no-hardcoded-env-urls` warning concerns the unchanged SQL endpoint;
  no compile/provider error exists, and no unrelated endpoint rewrite is made.
- FullResourcePayloads preview (`--no-pretty-print`) has exactly one resource
  Modify: the existing pipeline. An exact recursive before/after comparison
  confirms only the cj1d-to-cj1e digest replacement, excluding server-owned
  lastPublishTime/etag. No resource creates/deletes; saved job, credential and
  dataset unchanged. The core helper's property-level summary is not a resource
  deletion count.
- Static identity review: template deploys no role assignments/network changes;
  same UAMI credential and execution environment. Live existing job-scoped
  Container Apps Jobs Contributor assignment was confirmed for the UAMI.
  Applicable inherited policy-assignment query returned empty; ARM validation
  passed. No AZD provisioning or environment creation applies to this existing
  standalone-Bicep pipeline-only publication.
- Session evidence prefix: `files/usd-*`, including build source manifest,
  before snapshots, SQL preflight, structured what-if and parameters.
- The initial candidate validation alone did not establish invoice execution.
  Successful corrected-release execution and independent acceptance are recorded
  at the beginning of this subsection.

### TaskMaster description correction, November 12 UTC

- Corrected immutable ACR build `cj1d` succeeded using the unchanged safe helper,
  exact allowlisted ordinary-file staging and verified source hashes.
- Image digest: `732f6f5de821b8db8a8515c9003a39b1dac479b7125c574a69c93dfbbc83a0a1`.
- Official `validate-deployment.ps1 -Scope group` passed CLI installation,
  authentication, Bicep compilation, ARM validation and what-if against the
  approved existing subscription/resource group.
- Full structured what-if shows one pipeline modification: only the execution
  image digest changes. Credential and dataset are NoChange. The read-only
  lastPublishTime property is a service-managed preview omission, not a resource
  deletion. No resource creation/deletion, RBAC/network or saved-job changes.
- Evidence: session files `task-description-adf.parameters.json`,
  `task-description-what-if.json`, current pipeline/job baselines and
  `task-description-acr-builds/adf-20261112T014619Z-63af4294`.
- Focused correction regression selection passed all 161 cases. The later broader
  CapEx selection has five legacy validation failures; no full-suite pass claimed.
- This proof validates image-only publication, not runtime or SQL acceptance.

Post-deployment acceptance: ADF run
`c2071ca2-de3b-11f1-9fad-84b1e26420af` and worker
`capex-task-determination-proof-abfn7lu` succeeded. Read-only verifier
`capex-task-determination-proof-hdnq1mi` succeeded, checked original-source hashes,
all ten invoices, accepted GPT-5.1 stages, live SQL reference hash, JSON/SQL
reconciliation and generic description equality for every selected NA code.
Actual label groups: six 5220A/SHELVING, nine 0007/ENVIRONMENTAL, six unresolved
NA labels. Regional persistence: 21 task suggestions, eight asset-class
suggestions, 29 assessments. Accounting: zero CAPEX, nine OPEX, 20 REVIEW.
Nine primary categories, all lines screened, zero repair/ARO signals, bundling
deferred. No human approval, ERP writes or historical row updates.
Verifier logs are retained as `task-description-verifier-console.txt`.

### SQL-governed regional workflow cj1c: November 11, 2026, 21:48 UTC

- Focused combined regression run: 163 passed, one infrastructure assertion failed.
  Corrected that assertion for ARM expression compilation; its exact rerun passed.
  All 164 selected cases are therefore verified. Focused governed-module Pyright
  passed with zero errors/warnings; this is not a repository-wide typing claim.
- Existing unchanged `Build-Push-CapexAdfAcr.ps1` built ACR run `cj1c` successfully
  with in-container CLI smoke. Digest:
  `ee6cd5650e97e9377002df37600e5922ddbd3ff3b16893d8977b56077cf16648`.
  The helper's 113 allowlisted files were staged byte-identically as ordinary
  files outside OneDrive; real links remained rejected. Original files and the
  helper's regular-file guard were not changed.
- Official `validate-deployment.ps1 -Scope group` with exact
  `sql-governed-adf.parameters.json` and a byte-identical staged copy of
  `infra/data-factory/capex-existing-demo.bicep`: CLI/auth/compile/ARM validation/
  what-if all PASS. Parameters retain the approved UAMI credential and explicit
  provisional/conditional demo modes, and enable `governedSqlReferences=true`.
- Full incremental `az deployment group what-if --result-format
  FullResourcePayloads --no-pretty-print` proves one existing pipeline Modify,
  two declared resources NoChange, and zero resource creates/deletes. A parsed
  before/after execution-body comparison asserts only the immutable worker image
  and `--governed-sql-references` are different. `lastPublishTime` is server
  metadata. The helper's text-line counts include nested property markers and
  are not resource change counts.
- Static identity review: the existing credential still references
  `cict-ai-cus-capex-id`; the worker uses that same client ID for SQL, Blob and
  model access. The existing scoped Blob contributor/OpenAI-user declarations
  remain unchanged; this template creates no role assignments or saved-job,
  factory-identity, network, registry or parent-resource changes. Central US
  remains allowed by the previously checked assignment and ARM validation.
- Candidate execution `capex-task-determination-proof-m4rxeua` Succeeded through
  the private network. The actual new loader validated 3 thresholds, 3 contextual
  exclusions, 31 repair indicators, 22 ARO indicators and 7 outcome categories.
  SQL reference SHA-256:
  `ffa82121b3e3845456c2dba0b5bd9b608413bbe9e25287516bb3dce204ce7a58`.
  Category UPDATE permission was 1; model calls and application writes were 0.
- This pre-deployment proof did not claim invoice acceptance. Subsequent
  publication and runtime evidence follow; independent SQL reconciliation
  remains mandatory.

### cj1c publication and execution: November 11, 2026, 22:11 UTC

- Scoped incremental deployment `capex-sql-governed-cj1c` Succeeded.
  Semantic baseline/readback comparison confirms only the validated image/mode
  changes; ADF service defaults are preserved. Same-client/API readback confirms
  the saved job is exactly unchanged (the older REST API omits `imageType`).
  Existing UAMI registry/Blob/model/job roles were read and verified, not changed.
- ADF run `d6ca5111-e1ab-4f6f-b186-454fad2b1d40` Succeeded at 22:02 UTC.
  Its actual worker `capex-task-determination-proof-c2m3cd3` used the pinned
  image, governed option and exact workflow RunId, and Succeeded at 22:01 UTC.
- Existing workspace `d370bca3-708d-4fd7-b477-1fa1ceb0088a`, queried explicitly
  for that RunId/time range, retains the worker's completion summary: four
  sources, ten model invoices, 29 assessments, 21 task rows, eight asset rows,
  11 OPEX, 18 REVIEW, zero CAPEX, 11 category suggestions, 29 screened lines,
  zero ARO signals and deferred bundling with zero decisions/groups.
  SQL persistence reports ten review documents and one review import.
  SQL policy hash matches the preflight snapshot; 27 model attempts/responses
  are reported. This is completion telemetry, not independent SQL acceptance.
- All 113 packaged-source hashes still matched the repository after deployment.
  Only the explicitly identified temporary build staging directory was removed;
  build manifests, immutable-image proof and operational evidence were retained.
- Independent verifier starts were explicitly rejected by REST and the standard
  CLI with `JobStartOverrideAuthorizationFailed` / required
  `Microsoft.App/jobs/write`, despite an effective Contributor-style action
  listing. No uncertain start was retried and no roles, networking or saved-job
  configuration were changed. The user was unavailable to resolve access.
  Resource Health does not support this job type; unavailable replica logs were
  replaced by the existing centralized completion record, not fabricated data.
- Final acceptance is BLOCKED until authorized verifier execution is restored
  or the SQL colleague runs the repository's two same-run read-only verification/
  presentation queries. No additional schema migration or invoice rerun is
  requested. Do not label independent reconciliation as passed.

### Extraction feedback isolation cj1b: November 11, 2026, 17:23 UTC

- cj1a published successfully, but its exact ADF run
  `8c521c06-d72e-4894-941e-7b27147386c1` Failed. Worker
  `capex-task-determination-proof-55auswj` rejected extra `validationFeedback`
  echoed into the second PDF extraction response. No SQL acceptance was claimed
  and no verifier was started for that failed processing run.
- Reproduced that exact Pydantic extra-field failure in two isolated PDF tests.
  Put arithmetic feedback in existing instructions rather than a new top-level
  request field; keep strict output validation and the two-attempt bound.
  Correct retries recover; persistently inconsistent source values stay blocked.
- 18 focused tests passed, including feedback echo and EV eligibility coverage;
  both production modules Pyright zero errors/warnings. Workbook-dependent
  integration cases remain locally blocked by source-workbook read denial.
  Source document contents/permissions and other users' processes were untouched.
- ACR cj1b Succeeded with CLI smoke. Digest
  `d574e05d1ad4a28b4c23b7bebdeda41bb646d5f71bb3edf2c7a7fc857f42f2b5`.
  Full exact-parameter deployment validation and image-only preview follow below.

### EV candidate-eligibility guard cj1a: November 11, 2026, 17:00 UTC

- The isolated regression reproduced the defect: generic Electrical Installation
  was offered task 6805 despite no EV evidence. After the catalog-family guard,
  generic electrical work has no EV candidate, while explicitly identified EV
  charging installation retains its valid candidate and asset class.
- Focused new eligibility regressions plus existing strict task tests: 16 passed.
  Changed production module Pyright: zero errors/warnings. The earlier full
  81-case selection passed for cj19; the new change is limited to opt-in task
  candidate eligibility.
- ACR run cj1a Succeeded, including container Python 3.12 build/CLI smoke.
  Digest `4506f434e5fe22923f96beef1c963f33f103d339039ee8e1afd9755ef5b306b9`.
  All 109 built-source hashes match the working source.
- Official core helper with exact `pipeline-ev-guard.parameters.json`:
  CLI/auth/compile/ARM validation/what-if all PASS. Full structured comparison
  verifies one existing pipeline Modify: image digest only; server-owned
  lastPublishTime excluded. No resource creates/deletes, RBAC or network changes.
- Retained static role declarations and approved job scope are unchanged.
  The same applicable policy scope was checked earlier in this continuation.
  Current worker/job safeguards must be read back after publication.
- cj19's ADF run Succeeded and SQL reconciled all ten invoices, 29 linked
  assessments and 29 model bundling decisions. Kimley had nine selected task
  codes; Bruegmann had six SHELVING codes. The extra acceptance assertion
  deliberately failed its unsupported EV selection. Historical outputs are
  retained as unapproved hypotheses, not silently rewritten.

### Arithmetic re-extraction candidate cj19: November 11, 2026, 16:33 UTC

- ACR cj19 Succeeded with digest
  `fddcff7806f289bbf01b2ab88e2b8d7394def65cb258fb651f3b9a20240d5857`;
  container Python 3.12 build/CLI smoke passed.
- Official core helper with `pipeline-arithmetic.parameters.json`:
  CLI/auth/compile/ARM validation/what-if all PASS. The full structured
  comparison verifies one existing pipeline Modify, changing only the image
  digest; server lastPublishTime is excluded. No RBAC/network/schema expansion.
- Exact final retry implementation: 32 integration/job tests passed, including
  recovery and persistent-failure cases; both changed production modules have
  zero Pyright errors/warnings. Strict mode does not acquire an extra attempt.
- The expanded regression initially stopped on Windows PermissionError reading
  the existing local source workbook. The user closed the workbook; at
  approximately 16:40 UTC all 81 selected tests passed and both changed modules
  passed Pyright with zero errors/warnings. All 109 image-manifest source hashes
  and the exact previously validated cj19 parameters were reverified.
  No source contents, permissions or another user's processes were changed.
- The workbook-access validation failure is resolved. Continue the official
  workflow through RecordProof/ResolveErrors/UpdateStatus before deployment.
  At this proof-recording point cj19 is not yet deployed.
- Updated read-only presenter SQL was separately verified live against cj17
  full-coverage RunId `88af3a13-cf3f-4825-b45e-3821a5c75c4e` by execution
  `capex-task-determination-proof-2vcrjst`, Succeeded. All result sets and
  same-run SQL reconciliation passed. This does not certify the newer worker.

### Task-quality continuation cj18: November 11, 2026, 16:07 UTC

- Official `validate-deployment.ps1 -Scope group` with exact
  `pipeline-quality.parameters.json`: CLI/auth/compile/ARM validation/what-if
  all PASS. Full structured comparison verifies one existing pipeline Modify,
  changing only the worker digest; server lastPublishTime is excluded.
- ACR cj18 Succeeded with digest
  `372b7a2e3e66945efa265b24fa5f84e1fa6d22f3ac15c5414a168fb62f93d15b`;
  container Python 3.12 CLI/build smoke passed.
- Focused integration/job/atomic-SQL/task selection: 79 tests passed.
  Changed production module Pyright: zero errors/warnings.
- Live no-SQL task requests covered all ten invoices. Catalog-description
  context recovered six Bruegmann SHELVING suggestions from archive-normalized
  lines, retained ambiguous codes, and withheld unsupported EV/terminal tasks.
  This smoke is not fresh PDF extraction or SQL business acceptance.
- The saved job, identity, network and RBAC declarations are unchanged.
  Applicable inherited-policy scope is unchanged from the successful cj17
  check. Only the existing pipeline's pinned worker image is being updated.
- cj17's actual ADF run `88af3a13-cf3f-4825-b45e-3821a5c75c4e` and read-only
  verifier `capex-task-determination-proof-hfs2atu` Succeeded. SQL reconciled
  ten invoices, 29 model lines/bundle decisions, 14 selected codes, 14 CapEx,
  14 OpEx and one accounting Review. Its specialized task hypotheses prompted
  this continuation; do not present cj17 as validated accounting/mapping truth.

### Conditional recommendation image cj17: November 11, 2026, 15:43 UTC

- Official `validate-deployment.ps1 -Scope group` for
  `infra/data-factory/capex-existing-demo.bicep` and the session's exact
  `pipeline-conditional.parameters.json`: CLI/auth/compile/ARM validation/
  what-if all PASS.
- Final digest:
  `e786f4216a329194a2f6a30b6a5d9e18da04cba5163bb8b45c073e686228893d`.
  ACR cj17 Succeeded, including Python 3.12 CLI/ODBC/PDF/workbook build smoke.
- Full structured preview saved as `pipeline-conditional-what-if.json`.
  Programmatic before/after comparison verified exactly one existing pipeline
  resource Modify: only image digest and `--recommendation-mode conditional-demo`
  in the execution override; server-owned lastPublishTime metadata aside.
- Final targeted recommendation/contracts/atomic-SQL selection: 121 passed.
  Infrastructure/SQL safeguard selection previously passed 62 cases; final
  changes since then are worker-only. Eight changed production modules:
  Pyright zero errors with the actual `.venv314` interpreter.
- Applicable policy assignment lookup for the existing resource-group scope,
  including inherited assignments, returned no assignments; ARM validate passed.
- No RBAC declarations added. Live UAMI job-scoped Container Apps Jobs
  Contributor verified. Both saved proof/Friday images, manual mode, retry zero,
  parallelism one and timeouts (900/1800 seconds) remain unchanged.
- Live no-SQL model checks rejected the broad-catalog strategy after it selected
  an unsupported specialized rack. Final category-first retrieval demonstrated
  supported general SHELVING suggestions (`5220A`) while retaining ambiguous
  variants as Review. No unsupported smoke result was published to SQL.
- Infrastructure validation is not business acceptance: after publication,
  execute ADF and verify actual per-invoice codes/recommendations in SQL.

### November 11 cj14 explicit provisional-demo publication, approximately 14:50 UTC

- Official validation helper passed CLI/authentication/Bicep compilation/
  ARM validation/what-if with `pipeline-cj14.parameters.json`.
- FullResourcePayloads preview was saved and allowlist-checked: exactly one
  resource Modify, the existing pipeline. Its StartJob body equals the prior
  body after replacing only the image digest and inserting the explicit
  `--pdf-recommendation-mode provisional-demo` arguments. The only other
  property delta is server-owned lastPublishTime. No resource creates/deletes.
- Static identity/RBAC scope is unchanged; the already-live-verified UAMI
  job Contributor grant is reused. No role assignments are deployed.
- ACR cj14 Succeeded, with image digest
  `e843176c81a289f68322fb64ab9c210ec76241f604747f6a12b0bcaaaa6f7e7a`.
  Build smoke checks passed on Python 3.12. Targeted extraction/worker/SQL/
  infrastructure checks passed after correcting the test-only assertion.
  Changed runtime modules report zero type errors.
- Default-strict behavior, explicit warning retention, mandatory pending
  analyst status, unsupported references and hard-failure gates are tested.
  Model results remain unapproved demo recommendations; Power Apps is deferred.

### November 11 corrected workbook validator image, approximately 14:25 UTC

- Original-source run `ca0fcdbe-e706-40d1-b9df-48b6bd060ff3` passed SQL but
  exposed bound-classmethod reuse in the workbook UTC validator. It failed
  intake before model processing and result persistence.
- Changed the shared validator to a static method, retaining timestamp rules.
  Normalization, intake, worker and infrastructure regression selection passed;
  changed module Pyright reports zero errors. The 27 infrastructure tests
  passed again after updating the handoff's candidate digest.
- ACR run `cj13` Succeeded, digest
  `3f9239c659b7f36372e8e7eba75a7b763ba26fe4bac1af101485ae30a8c26a11`.
  Its Python 3.12 Docker build executes actual workbook-model construction,
  in addition to existing ODBC/import/CLI smoke checks.
- Official core helper: CLI/authentication/Bicep build/ARM validate/what-if
  all PASS with `pipeline-cj13.parameters.json`.
- Full structured preview has exactly one resource Modify: existing
  `pl_capex_intake_check`. The StartJob override body changes only its image
  digest; lastPublishTime is server metadata. No identity, credential, Blob,
  dataset, saved job, RBAC or network configuration changes.
- Existing job-scoped UAMI Contributor assignment verified live again.
  No new role assignments are part of this deployment.

### November 11 ADF UAMI continuation, refreshed PIM session

At approximately 14:00 UTC, refreshed CLI authentication resolved the earlier
validate/what-if authorization failure. The following apply only to the
approved existing-assets ADF UAMI continuation:

- `tools/Test-CapexAdfUami.ps1` completed live validation and FullResourcePayloads
  previews for both templates. Final snapshots/parameters/previews are in the
  session evidence directory `files/uami-final-20261111`.
- Official `azure-validate/references/recipes/scripts/validate-deployment.ps1`
  ran for both Bicep templates with their corresponding generated parameter
  files: CLI, authentication, compilation, ARM validation and what-if PASS.
  The identity helper was repeated with the final parameters to preserve
  `trustModeClaimForMi` exactly.
- Full identity preview: only existing factory `identity.type` changes to
  `SystemAssigned, UserAssigned` and its UAMI map gains the approved existing
  identity. No security-mode, tag, network or factory-property delta remains.
- Full pipeline preview: Create `credentials/cred_capex_uami`, Modify existing
  pipeline's three ARM activity authentication settings and annotation.
  Dataset unchanged; publication metadata is server-owned noise.
  No resource Delete or unrelated resource changes. The core helper's summary
  counts property deltas as well as resources; structured previews are the
  resource-level authority.
- Static RBAC review: no role definitions or assignments are deployed.
  Existing UAMI principal `cf7d7929-5beb-426b-bd19-493c5c0c506d` has verified
  Container Apps Jobs Contributor only at the proof-job scope.
- Applicable policy assignment query (including inherited scope) returned no
  assignments; ARM provider validation passed for the target configuration.
- 27 infrastructure/conformance tests passed. PowerShell syntax and mocked
  handoff execution passed. Both worker image and saved job definitions are
  outside the planned changes.

This proof does not claim successful invoice execution or analyst review.

### November 4 SQL-specific live rehearsal

The user authorized proceeding from the verified ACR image to the live
end-to-end rehearsal: add only `capex-demo-v2-sql`, first run the read-only
10-invoice/30-line checkpoint, then execute with the reviewed input digest
and fresh workflow/artifact IDs. No source reset/reload, legacy job changes,
approval/handoff writes or event publication is included.

Current validation commands/results are recorded here as they complete.
The October proof below belongs to older workloads and is historical.

- Official azure-validate workflow started; the current recorded step is
  `AddValidationSteps`. No failed core check was marked complete.
- Official core helper: CLI/authentication PASS, SQL Bicep compilation PASS,
  ARM template validation PASS, what-if FAIL (`AuthorizationFailed` for
  `Microsoft.Resources/deployments/whatIf/action`).
- A separate structured ARM POST to
  `deployments/capex-sql-preflight-verify/whatIf` independently returned the
  same HTTP 403. This is not just the CLI's secondary response-consumed error.
- Subscription is Enabled. RG permission metadata advertises Contributor
  and deployment actions, and the RG deny-assignment query returned empty;
  nevertheless the actual what-if request is denied. Do not infer success
  from permission metadata or bypass the failed check with a direct PUT.
  Refresh the operator's Azure/PIM session or use an authorized operator.
- Azure MCP policy listing and current assignment parameters were reviewed:
  Central US is allowed; the template inherits all five required tags
  (`application`, `project`, `owner`, `environment`, `maintainer`).
- Static identity review: the SQL job reuses the existing UAMI for registry,
  Blob and SQL access and adds no roles, credentials or model endpoints.
  Existing Blob role design is container-scoped; SQL migrations 008/011
  cover the operator-reported object grants. Runtime access is unproven
  until the job can actually execute.
- The verified image remains run `cjv`'s immutable digest. No image rebuild,
  source reload/reset, new SQL migration, Container Apps job creation/start,
  snapshot, decision persistence or model call occurred during this attempt.
- Operator handoff consists of the compiled SQL job ARM template and
  digest-pinned, read-only `sql-preflight.parameters.json`. The runbook gives
  the authorized-operator commands. Overall plan remains Ready for Validation.
- After the reported login refresh, the official helper still received
  `AuthorizationFailed` for both deployment validate and what-if actions.
  A fresh device-code login was then started in this session. The user
  reported successful authentication followed by an organization access-policy
  rejection at approximately 16:37 Eastern on November 4. The local login
  attempt was stopped; no alternative flow or policy bypass was attempted.
- An Entra administrator must inspect that sign-in's Conditional Access
  details to identify the actual policy and approved authentication path.
  Alternatively, an authorized Circle K operator can execute the prepared
  handoff from an approved environment using an approved sign-in method.
  Docker, an image rebuild and source-data reload are not required.

Validation completed on 2026-10-28 against:

- Tenant: `19da1f3c-d958-44ea-850d-195c1502525c`
- Subscription: `NA AI Dev/Test`
- Subscription ID: `0451df15-250e-42f5-b15c-f19a9bb9c21a`
- Resource group: `cict-aisandbox-cus-rg`

### Source and build verification

- Focused Function, package, and Task Determination tests: 16 passed.
- Complete `test_capex*.py` suite: 130 passed.
- The existing Pydantic `json_encoders` deprecation warning is
  non-blocking.
- Service Bus, RBAC, and Function Bicep templates compiled
  successfully with `az bicep build`.
- The Function template was corrected to target the existing
  `cict-ai-cus-func` app and to use identity-based
  `AzureWebJobsStorage` settings. The obsolete storage-key parameter
  and content connection string were removed.

### ARM validation and what-if

- `az deployment group validate` passed for the Service Bus template.
- Service Bus what-if reported only the existing topic and
  `invoice-agent-invocation` subscription as `Deploy`; it reported no
  `Create`, `Modify`, or `Delete` changes.
- `az deployment group validate` passed for the Function template.
- Function what-if reported only the existing `cict-ai-cus-func` site
  as `Deploy`; it reported no `Create`, `Modify`, or `Delete` changes.
- RBAC Bicep compilation passed. ARM validation of role assignments is
  not part of the remaining deployment because the caller does not
  have `Microsoft.Authorization/roleAssignments/write` and all
  required assignments were pre-provisioned by an authorized
  administrator and verified live.

### Policy and identity verification

- Central US is allowed by the subscription location policy.
- The existing Function has the required `application`, `project`,
  `owner`, `environment`, and `maintainer` tags.
- The Function uses UAMI `cict-ai-cus-capex-id`.
- Live UAMI roles were verified:
  - Azure Service Bus Data Sender and Receiver on the InvoiceReady
    topic.
  - Storage Blob Data Contributor on the invoice `landing` container.
  - Cognitive Services OpenAI User on the Foundry account.
  - Storage Blob Data Owner, Storage Queue Data Contributor, and
    Storage Account Contributor on `cictaicusfuncst`.
- A read-only UAMI SQL diagnostic execution
  `capex-task-determination-proof-ii1wpmw` verified:
  - `SELECT` on `pub.v1_TaskMaster`.
  - `SELECT` and `INSERT` on `task.TaskSuggestion`.
  - No `UPDATE` or `DELETE` permission.

### Function package verification

- Package: `dist/capex-invoice-agent-invocation.zip`
- SHA-256:
  `B18866EDCB74E958B87E33FC9F4A5B8AABFBBDCC9C235577056A858621FC9B5F`
- Size: 232,072 bytes
- Files: 85
- The package contains `function_app.py`, `host.json`,
  `requirements.txt`, and tracked `autarch` runtime source.
- The package contains no `local.settings.json`, bytecode, or
  `__pycache__` entries.

### Validation result

All checks required for the code-only Function deployment passed.
Existing Service Bus, RBAC, storage, SQL, and Function infrastructure
were preserved. The recorded ZIP package was published and trigger
discovery and runtime health were verified.

## Pre-deployment checks

Before changing Azure:

1. Confirm the active tenant and subscription exactly match this plan.
2. Confirm the working tree is clean and the branch contains all source-baseline commits.
3. Run all `test_capex*.py` modules successfully.
4. Compile the Service Bus, Function, and RBAC Bicep files.
5. Build the Function package and record its SHA-256.
6. Confirm the Foundry endpoint and `gpt-5.1` deployment still exist.
7. Confirm the CapEx UAMI IDs match this plan.
8. Confirm the SQL database is reachable using approved Microsoft Entra authentication.
9. Capture current Service Bus topic settings.
10. Capture any existing Function App configuration and deployment state.
11. Run ARM what-if for each Bicep deployment.
12. Review what-if output and stop on destructive replacement or deletion.

## Deployment sequence

### Phase 1 - Database

1. Apply migration 005.
2. Verify `ref.TaskMaster` and `pub.v1_TaskMaster` exist.
3. Apply the one-time US TaskMaster seed.
4. Verify exactly 761 published US rows.
5. Verify exactly 761 distinct task codes.
6. Verify the published source hash matches the governed SHA-256.
7. Apply migration 006.
8. Verify the TaskSuggestion columns, constraints, and unique `(eventId, lineId)` replay index.

Stop immediately if any row count, uniqueness check, hash check, or schema check fails.

### Phase 2 - Messaging and RBAC

This phase is already provisioned. Preserve the existing resources and
verify them before the code deployment:

1. Verify subscription `invoice-agent-invocation` and its
   dead-letter/retry settings.
2. Verify the CapEx UAMI has its required Service Bus, Blob, Foundry,
   and dedicated host-storage roles.
3. Do not redeploy RBAC from the current caller because it does not
   have role-assignment write permission.

### Phase 3 - Function infrastructure and code

1. Preserve the existing validated Function infrastructure.
2. Verify the UAMI attachment.
3. Verify identity-based host-storage and Service Bus settings.
4. Verify no Foundry API-key setting exists.
5. Deploy the recorded Function ZIP with remote dependency build enabled.
6. Wait for deployment completion.
7. Verify the Function host is healthy.
8. Verify the Service Bus trigger is discovered and listening.
9. Verify Application Insights receives startup telemetry without credential errors.

### Phase 4 - End-to-end proof

1. Use the approved Bruegmann demo invoice.
2. Produce or replay one governed `InvoiceReady` event.
3. Capture the event ID, package ID, run ID, invoice ID, and correlation ID.
4. Verify the dedicated subscription receives and completes the message.
5. Verify the Function loads the matching invoice package.
6. Verify the Function loads the governed TaskMaster catalog.
7. Verify the CapEx UAMI invokes `gpt-5.1`.
8. Verify strict JSON is accepted only when every source line is represented exactly once.
9. Verify all returned task codes exist in `pub.v1_TaskMaster`.
10. Verify one `task.TaskSuggestion` row per invoice line.
11. Verify every line is `SUGGESTED` or `UNRESOLVED`.
12. Replay the same event.
13. Verify no duplicate logical rows are created.
14. Capture SQL and telemetry evidence for Jira closure.

## Acceptance criteria

The deployment is successful only when all conditions are true:

- `pub.v1_TaskMaster` returns 761 US rows and 761 distinct task codes.
- TaskMaster provenance matches the approved workbook SHA-256.
- Migration 006 is present and replay protection is enforced.
- Subscription `invoice-agent-invocation` is active with the planned settings.
- The CapEx UAMI has the Foundry model-user role.
- The Function uses the UAMI for Service Bus, Blob, SQL, and Foundry access.
- No Foundry API key exists in Function configuration.
- A real InvoiceReady event produces one durable result per invoice line.
- Every suggested task code is governed by `pub.v1_TaskMaster`.
- Replaying the same event does not create duplicate logical rows.
- Correlation IDs connect the event, Function execution, model invocation, and SQL rows.
- Dead-letter count remains zero for the successful demonstration.

## Rollback and containment

The preferred rollback is containment rather than destructive database reversal.

1. Disable Function `capex-invoice-agent-invocation`.
2. Disable subscription `invoice-agent-invocation`.
3. Preserve dead-lettered and active messages for diagnosis.
4. If this was an update, redeploy the previously captured Function package and configuration.
5. Remove the new Foundry role assignment only if access must be revoked.
6. Do not drop `ref.TaskMaster`, `pub.v1_TaskMaster`, or `task.TaskSuggestion` during incident response.
7. Do not delete seeded governance data or persisted evidence.
8. Correct the issue in source, rerun validation, and deploy through a revised approved plan.

Because migrations 005 and 006 are additive and the TaskMaster seed is governed evidence, database rollback is not performed automatically.

## Known risks and mitigations

- RBAC propagation delay:
  Deploy RBAC before the Function smoke test and retry only permission-denied failures for a bounded period.
- Model output contract failure:
  Reject malformed or incomplete output; do not create success-shaped fallback rows.
- Unsupported task code:
  Reject the response before persistence.
- Duplicate Service Bus delivery:
  Enforce unique `(eventId, lineId)` persistence.
- Partial SQL persistence:
  Persist all invoice lines in one transaction.
- Function dependency omission:
  Use and validate the deterministic package builder.
- Trigger authentication error:
  Use hierarchical identity-based Service Bus settings with the UAMI client ID.
- Demo message failure:
  Retain the message in the dead-letter queue and capture telemetry before retrying.
- Unexpected ARM replacement:
  Stop deployment if what-if shows deletion or replacement of shared resources.

## Evidence to retain

- Git commit hashes.
- Complete CapEx test result.
- Bicep compilation result.
- Function package SHA-256.
- ARM what-if outputs.
- SQL migration output.
- TaskMaster row-count, uniqueness, and source-hash query output.
- RBAC assignment output.
- Service Bus subscription configuration.
- Function deployment result.
- Function and Application Insights correlation logs.
- Foundry invocation result metadata.
- Final TaskSuggestion SQL rows.
- Replay/idempotency query output.

## Execution record

- Formal plan approval was recorded on 2026-10-22.
- The database phase was completed and validated before the remaining
  messaging, RBAC, and Function deployment phases.
- Live TaskMaster validation returned 761 published US rows and 761
  distinct task codes with the approved workbook SHA-256.
- TaskSuggestion schema validation confirmed five new columns, four
  trusted constraints, three required indexes, a unique event-line
  replay guard, and zero duplicate event-line groups.
- CICT-189 Function deployment completed through the ARM OneDeploy
  endpoint because the Function SCM endpoint is private:
  - Final package SHA-256:
    `B18866EDCB74E958B87E33FC9F4A5B8AABFBBDCC9C235577056A858621FC9B5F`.
  - OneDeploy deployment ID:
    `2327b442f1da45a8aa2b2f544dd99b3d`.
  - Deployment completed successfully at
    `2026-10-28T18:25:53.0686424Z`.
  - Function `invoice_agent_invocation` was discovered with the
    `capex-invoice-ready-v1` topic and `invoice-agent-invocation`
    subscription placeholders.
  - Function App `cict-ai-cus-func` remained `Running` with public
    network access disabled.
- The first controlled CICT-190 delivery exposed and dead-lettered on a
  camelCase-to-snake_case deserialization defect. The Function boundary
  was corrected to parse the published InvoiceReady v1 contract through
  `InvoiceReadyMessage.from_properties`, covered by regression tests,
  rebuilt, and redeployed. The one controlled failed message was then
  removed from the dead-letter queue without removing any other message.
- CICT-190 end-to-end and replay proof completed successfully:
  - Proof execution:
    `capex-task-determination-proof-quvb5fx`.
  - Proof script SHA-256:
    `E3BF8426E7E92F760E489D42816D83B88394749124E879F0CE03AB1F66899396`.
  - Event ID:
    `evt-06d9fc90-73ce-5e2f-ac87-32b9fbc72841`.
  - Event payload SHA-256:
    `372066D57D1AFFD2313C6A71952C2F829C441247DB30B2B6300C287BD1456791`.
  - SQL baseline was zero rows and the governed US TaskMaster contained
    761 task codes.
  - Initial delivery persisted exactly 12 rows with 12 distinct line
    IDs, zero duplicate event-line groups, zero unresolved lines, and
    zero ungoverned task codes.
  - Reusing the same broker message ID proved Service Bus duplicate
    suppression.
  - Publishing the identical event body under a distinct proof-only
    broker message ID forced application replay and completed
    successfully.
  - The final durable row SHA-256 remained
    `0D29CD66BE22833A283C52AB3983D1E67A3BF08FFDD231AC146AF89F1EC4CAA5`,
    and the final SQL row count remained 12.
  - Application Insights recorded exactly two successful Function
    completions, each reporting `persistedLineCount: 12`, and no
    post-fix exceptions.
  - Final Service Bus active and dead-letter counts were both zero.
- Final live role verification for UAMI `cict-ai-cus-capex-id` passed:
  - Azure Service Bus Data Sender and Receiver on the InvoiceReady
    topic.
  - Storage Blob Data Contributor on the invoice `landing` container.
  - Cognitive Services OpenAI User on the Foundry account.
  - Storage Blob Data Owner, Storage Queue Data Contributor, and
    Storage Account Contributor on `cictaicusfuncst`.

## Approval

- Requested by: Rachael Phillips
- Reviewed by: Rachael Phillips
- Approved by: Rachael Phillips
- Approval date: 2026-10-22
- Status after approval: `Approved`
