# CapEx end-to-end demo: presenter script

**Audience:** Circle K. **Target:** Thursday, November 12, 2026.
**Length:** 12-15 minutes, excluding the batch's processing time.

> The model recommends. Application code validates and persists.
> The analyst reviews and decides. No ERP posting occurs.

## Category corrections (awaiting fresh live verification)

Supporting `PO_REFERENCE` exports now expose their original `Order Number`
values to Nuvolo recognition using source-file/row-qualified PO keys. Invoice
POs, PO-line identities, allocations, totals and `Order Checked` approvals are
not inferred from them. Conflicting/malformed FWKD/FFX references still flag
Nuvolo but leave the numeric work order unresolved for review.

Potential bundling review is distinct from a recorded allocation-backed group.
The enabled SQL category may be suggested for source-supported related asset,
component or acquisition/installation costs of capitalizable nature, including
below-threshold lines; their accounting recommendations do not change.
Keywords, matching classifications and batches of independent units alone are
insufficient. Source citations stay within the same invoice/package and region;
Europe, Canada and US must not be combined. EU asset/source review does not use
NA PO distributions as EU allocation authority. An inapplicable regional
distribution check is not displayed as an evaluated financial grouping.

The accounting prompt explicitly distinguishes positive OPEX evidence from
missing capital evidence, routine repainting from qualifying improvement, and
new-asset installation from unresolved relocation/disposal attribution. These
semantic decisions require fresh source-grounded live verification; unit tests
do not establish that the model made the right business judgment.

An invalid task response receives at most one audited correction using the
identical per-line candidate set and original evidence. The rejected raw
response remains in the audit; candidates are never widened or substituted.
A second invalid response stops the run before final SQL/report publication.

**Current live verification:** the cj1w processing run failed on an
out-of-candidate task code. After resolving the stale CLI authentication cache,
corrected image cj1x passed build, source-probe and official Azure validation,
then was deployed to the existing pipeline only. Approved run
`aa6c301a-6352-4d14-8cc9-e53c87aafed7` subsequently failed. Until a corrected
run's actual SQL and report readback passes, the earlier HTML remains historical and must not
be presented as the corrected result. This continuation requires no new SQL
tables.

That run subsequently failed category validation before final publication:
the model copied two identities incorrectly, then corrupted an accented source
quotation on retry. The next candidate supplies readable Unicode and each
line's exact source description with identity-specific feedback. Wrong identities,
invented/transformed quotations and a second invalid response remain rejected.
No successful corrected HTML is claimed until the next live run is verified.

The cj1y candidate subsequently passed 308 affected tests, fresh source proof,
official deployment validation and a real-model replay of all 27 category
identities/quotations in one call with no validation error. It was deployed to
the existing pipeline only. Fresh approved processing run
`f896c42c-2807-4902-871c-154c702788d0` failed before final SQL/HTML: ambiguous
mixed teardown/new-work-surface costs carried established maintenance/exclusion
flags without the required exclusion citations. The next candidate clarifies
that uncertain screening remains REVIEW with no established flags, supplies
each active exclusion's exact SQL citation and retains strict rejection.
Unspecified relocation likewise remains REVIEW unless the source establishes
qualifying asset attribution; nearby new furniture/flooring is not proof.
All 312 affected tests pass. Fresh-image validation, real-model replay and
completed SQL/HTML readback still gate completion. No new SQL tables are needed.

The stronger cj21 image passed fresh source/model probes and the official
validation workflow and was deployed to the existing pipeline only. Approved
run `fd38cf0d-f81e-488d-8132-8a9b26c8c27f` failed potential-tag source validation. The private replay
verified uncertain relocation and teardown as REVIEW, not established expense;
it was not a persisted E2E result. Final SQL, source and actual HTML verification
remain required. The new cj22 candidate supplies exact description/identity
constraints to potential screening. Every line must be returned, including
untagged lines; shipping hazards and quantity/price-expanded page quotations
are not original line evidence or proof of ARO retirement. Strict validation
and the two-response limit remain. All 316 affected tests pass.

Cj22 subsequently passed its 27-line real-model potential-screening replay
in one call with no validation errors, fresh 60-source proof and official
Azure validation. Deployment was then denied because the account's effective
permissions had returned to read-only. The published pipeline remains cj21;
no cj22 processing run was submitted. Approved PIM access/session refresh,
deployment and a successful full SQL/HTML readback are still required.

The morning CLI refresh subsequently restored Contributor access. Unchanged
cj22 hashes and core/structured deployment validation were rechecked, and
pipeline-only deployment succeeded. Approved full run
`9d5ea44e-635b-4763-9da1-42fa951076c0` is in progress; final current-run
SQL/source/HTML and browser readback still gate completion.

The morning run failed before invoice processing on an initial SQL login
timeout. The database is serverless with a 60-minute auto-pause setting;
Azure health is Available. A worker-side read-only SQL readiness query
subsequently passed and confirmed zero assessments for that failed run.
The SQL-ready retry `94dc9382-02a7-4a9e-9159-1020a3005939` is in progress.
For a demo after an idle period, confirm SQL readiness before submitting
billable invoice processing; do not change firewall/network rules to work
around a timeout or call an unverified run complete.

The SQL-ready retry subsequently failed accounting citation validation on
two repainting lines: valid routine-maintenance exclusions established OPEX,
but a separate repair-indicator flag lacked its own applicable citation.
Cj23 makes indicator citations explicit and permits leaving that unproven
catalog flag false without changing independently established OPEX/exclusions.
All 320 affected tests pass. Fresh image/model validation, deployment and
completed current-run SQL/HTML verification remain required.

Cj23 then passed fresh 60-source proof, the three-line real-model repainting
replay (one call, no validation errors) and the official validation workflow.
Pipeline-only deployment succeeded. Approved full run
`afda17dd-1745-4377-a8e2-1507ca3676f1` failed potential-tag validation before
publication: the model borrowed evidence from separate European invoices
sharing a ledger prefix, on both responses. No completed corrected report is
claimed. SQL-governed potential screening now isolates each invoice/package
per audited request; source/citation validation remains strict and legacy
non-SQL batching is unchanged. 323 affected tests pass. This new candidate
still requires fresh build/model/source proof, official validation, deployment
and final persisted SQL/source/HTML/browser verification.

Cj24 then passed fresh 60-source proof and the real-model isolated replay:
16 original invoices/packages, 27 lines, 16 calls and zero validation errors.
Official revalidation and pipeline-only deployment succeed. Approved full run
`33138dd5-3266-41c7-b639-5568da461114` passed all model stages, but SQL
persistence rolled back because original invoice 001413 has no prep.Invoice
header. Independent readback confirms zero assessments committed. No new SQL
tables are needed. The runtime lacks invoice INSERT permission, and the
signed-in terminal cannot access SQL over the blocked public path.

**Required administrator action:** run
[`load_capex_nuvolo_source_invoice_header.sql`](../../sql/admin/load_capex_nuvolo_source_invoice_header.sql)
in `cict-ai-cus-sqldb` using the existing approved private SQL connection.
This source-only, conflict-checking query inserts the missing TRANSPAL invoice
header without changing permissions, inventing allocations or creating tables.
Expect `NUVOLO_SOURCE_HEADER_READY`. Then verify the exact row and submit one
fresh full run; final SQL/HTML/browser acceptance still gates completion.

The administrator load now succeeds. Independent worker
`capex-task-determination-proof-5g8f4cb` verifies every original header field and
workorder 7260914. Fresh SQL-ready run
`cbe2501e-f162-4c4b-8c73-718c8ac31bd3` is in progress; the previous failed run
remains historical and is not relabeled successful.

HTML counts identify source invoice packages and financial lines separately.
Allocation-review counts are line counts, not invoice or potential-group counts.
Ledger/PDF supplier/invoice-number overlap remains subject to source
reconciliation, not an assumed additional invoice or silently merged spend.
JC normalization pairs `Cur Cod` with a populated `LT 2 Amount`; otherwise it
uses `LT 1 Amount`. Both original ledger amounts and the selected field remain
in source references. The verified Gilbarco 20294 row has EUR 2,157 in LT 2,
matching the original PDF; LT 1 is 16,123.79 and must not be presented as EUR.
When the original PDF and ledger match uniquely on original invoice number,
supplier, region, currency and total, the PDF supplies the charge lines and the
ledger is retained as supporting evidence, not duplicate expenditure. Multiple
matching PDFs fail reconciliation instead of choosing arbitrarily.

## Regional invoice intake

The November 23 live attempt found loose exports rather than ZIP-only inputs.
The continuation now discovers files recursively in `invoices/eur` and
`invoices/na`, groups each ABBYY header/Line Items/related CSV/JSON export with its
own PDF when available, and preserves every original member URI/hash/byte count.
Nested ABBYY page JPGs are preserved as supporting evidence, not extra invoices.
Repeated original `Position` values in these loose exports are retained in
source evidence, not deduplicated. Unique workflow line IDs remain derived from
CSV row order; duplicate source positions require review and do not establish
PO-line identities. The generic ABBYY adapter remains strict by default.
Original files are unchanged; run-specific derived ZIPs support the existing
normalizer and PDF extractor. Multiple headers/PDFs or orphaned files fail
explicitly rather than being silently omitted. Existing XLSX/ZIP inputs remain
supported, including nested files.

The observed Canadian `CA_MACS`/`CA_CTI01` export classes have blank country
cells and no original PDFs. Their recognized ABBYY export class supplies
disclosed Canadian/catalog routing, never the vendor/PDF filename or CAD alone.
Original blank country is retained in evidence and requires review.
CSV-only invoices retain all their supplied lines and receive task/accounting
model recommendations, but no PDF vision call is invented. Missing-PDF/source
verification warnings and original-file hashes appear in the HTML.
HTML separates recorded groups, eligible single-line candidates, allocation
reviews, and potential-bundling signals. Supporting-flag filters cover recorded
repair/maintenance, Nuvolo, ARO, never-capitalize, and source-review evidence.
Native Canadian task persistence validates codes against the explicitly
selected CA sheet, never the batch's US catalog or a merged MACS/CTI catalog.
Unresolved catalog routing stores an unresolved task, not an arbitrary code.
ADF PDF extraction v8 explicitly serializes localized numbers with decimal
points while keeping printed spelling in page quotes. Non-charge continuation
text remains a description/note rather than an invented zero-value line.
Schema-invalid output receives one audited source-grounded re-extraction,
sharing the existing two-attempt maximum with arithmetic retries. A second
invalid response stops the run; no coerced financial fallback is used.
The inspected FERTB8 PDF has three priced charges and an unpriced installed
software component. Its quantity/product identifiers must remain in cited
document notes, never as an invented zero-cost charge. Vendor article numbers
are not task codes. A PDF-level model probe must validate this distinction
before another full E2E attempt.
The ADF boundary now audits unambiguous one/two-digit decimal-comma
representations, retaining the untouched model response and original quotes.
Ambiguous three-digit comma values are rejected. Explicitly cited installed
components with both price fields null become reviewed context notes, never
zero-cost charges; unknown charge amounts still fail validation. Financial
line references are remapped after retaining every component quote.
Missing note citations can be supplied deterministically only when the note
matches complete original PDF text lines on a known page (ignoring whitespace
and decorative outer asterisks). The quote is copied from the original PDF
text and audited as such. A quoted excerpt inside narration must also match
complete original text lines; only the matched original text replaces the
narration in decision inputs. Duplicate uncited component narration is replaced
with the already-cited unpriced-component context. Original narration remains
in the untouched response and normalization audit. Unsupported guesses, partial
statements and source-text mismatches remain unresolved; no page or quote is invented.
The ADF entry point uses the repository's existing resilient provider wrapper.
Transient Azure OpenAI failures receive bounded transport retries (three total
attempts by default, with backoff); terminal errors still fail explicitly.
Transport recovery does not alter invoice values, bypass extraction validation
or grant extra schema/source-correction attempts.
Task retrieval accepts case/diacritic/punctuation variants only when they
uniquely match one label within the supplied regional catalog. Original model
responses remain untouched; ambiguous or unrelated labels fail with an audited
validation error. This does not select a different catalog or invent a task code.
EU asset-class menus omit classes ineligible for every invoice line. An invalid
model selection is audited and receives one bounded correction against the
original source and each line's unchanged eligible codes/evidence. Both responses
remain recorded; a second invalid response still fails. No code is substituted
and no financial value is changed to pass validation.

Verified regional run `2cb29837-80f9-427e-beb8-b0bfca9a89bb` succeeded on
November 23. Readback verified all 60 original files, 17 invoice packages and
28 financial lines, including 17 native NA task suggestions and 11 native EU
asset-class suggestions linked to 28 SQL assessments. The actual recorded HTML
is uploaded at `landing/capex/output/html/2cb29837-80f9-427e-beb8-b0bfca9a89bb/review.html`;
its Blob bytes, embedded workflow/snapshot hashes and twelve browser filter
cases were verified. Seven non-invoice workbook records remain excluded.
Two descriptions (`TLG system` and `ET`) remain awaiting classification because
the source does not establish the spend's nature; no category is guessed.
There are zero recorded bundle groups, 17 allocation/bundling reviews and 18
keyword signals. Keyword signals are not groups, and missing authoritative
PO-line allocation identities must not be replaced with invented financial
bundles. These results are suggestions, not Finance approval or ERP posting.
Loose-export manifests identify header/charge exports, PO/tax/supporting CSVs,
OCR JSON, PDF evidence and page images. Supporting CSV row counts and exact
records are visible in HTML with their source hashes. These are evidence only:
PO totals are not invoice spend, `Order Checked` is not accounting approval,
multiple PO references remain unresolved, and no PO-line allocation is inferred.

The existing `pl_capex_intake_check` now discovers direct files in the `landing`
container at `capex/invoices/eur` (Europe) and `capex/invoices/na` (US and Canada).
Its worker override uses `--input-base-uri` ending in `/landing/capex/invoices`
with `--regional-inputs`, so the worker enumerates the same two folders instead
of reading the four historical filenames. Neither stage reads `capex/input`
in this regional configuration. Nested folders and output folders are not inputs.

Both discovery activities must succeed. At least one direct file across the two
folders is required; one region may be empty. Each discovered file must use an
existing supported adapter: ABBYY ZIP or JC XLSX workbook. Unsupported formats
(including standalone PDF, JSON and CSV) fail explicitly before intake artifacts
or model calls; they are not silently skipped or treated as supported invoices.
ZIP/XLSX extensions do not guarantee that their internal schema is supported.
Duplicate source bytes or invoice package identities fail rather than overwrite.
The intake manifest records each exact regional source URI and content hash.
Invoice country/region must agree with the regional folder. Regional asset-class
routing uses an intake-owned folder marker, not the file extension; historical
runs without that marker retain their existing routing. Canadian ABBYY business-unit
country values are retained as `CA`, preventing the legacy adapter's broad
non-US-to-Europe label from bypassing the Canadian Review safeguard.

`--regional-inputs` is opt-in for local/historical runs; without it the four-source
rehearsal remains available. Deploy the updated worker image and ADF template
together. This change does not deploy Azure resources or verify the actual folder
contents. Blob enumeration requires the existing identity to have list access.
Processing remains opt-in via `processInvoices=true`.

The `na` folder does not identify a Canadian task catalog; neither CAD currency
nor the shared folder selects it. The SQL-backed worker reads active published
Canadian tasks separately from `Task Type - MACS` and `Task Type - CTI`.
An EC-series project (for example `27EC0008`) selects CTI. Explicit MACS/CTI
source context selects its named catalog; conflicting EC/MACS or mixed source/
project evidence requires Review. On November 23 the user approved a **temporary
POC assumption** that a known non-EC project selects MACS. That assumption is
disclosed in the result and HTML and requires analyst review; it is not a
confirmed production convention. Missing/unrecognized project and source context
produces separate catalog-labelled model suggestions with no selected task and
Review status. A missing/invalid Canadian SQL catalog fails before inference;
JSON-only and non-SQL-governed modes preserve reference Review for Canada.
US tasks must not be used as a fallback. The older Project/PO-line POPA load
remains paused; the separately approved distribution-reference approach below
does not authorize that load.

## USD-only assessment amounts (repository change; not deployed)

The SQL-governed workflow (`--sql-persist --governed-sql-references`) uses
`ref.BudgetExchangeRate`, not `ref.BudgetExchange`, for approved, effective
budget FX. Source amounts are multiplied by `UsdPerSourceUnit`; USD lines use
an identity rate of 1. No spot-rate lookup or model-generated FX is permitted.

Every assessed line, including extraction/reference-review lines, retains its
original currency, original unit cost and original line amount alongside the
conversion status, USD unit/line amounts, selected rate ID, rate provenance and
policy date. The original normalized invoice is not overwritten. Existing
`capex.InvoiceLineAmount` stores these run-scoped values, atomically with the
assessment and with exact readback checks.

All monetary accounting and final-category criteria in this workflow use each
independent **`LineAmountUsd`**, compared to the applicable **USD** threshold.
Neither the native amount, unit price, invoice total nor an invented project
total substitutes for that line amount. Legacy native-currency/unit-cost
threshold rows are never a fallback. Missing/ambiguous approved FX or an
applicable USD policy requires Review for threshold-dependent decisions.
Nature-based exclusions and FWKD/FFX Nuvolo precedence remain separate rules;
conversion evidence is retained for those lines too.

Existing schema handoff:
[`019_add_usd_budget_policy_support.sql`](../../sql/migrations/019_add_usd_budget_policy_support.sql).
This creates `ref.BudgetExchangeRate` and `capex.InvoiceLineAmount` if needed.
No new migration, rate import, live table change or deployment is performed by
this repository change. Authoritative project/site exceptions and bundling remain
deferred until their required context is available. Older JSON-only rehearsal
modes are not the SQL-governed workflow and do not establish USD-policy results.

## Slides 2-4: keyword signals, not automatic accounting decisions

The POC uses `CAPEX_Microsoft_AI_POC_V3 nov 11.pptx` as follows:

- **Slide 2:** Labor, Installation, Electrical, and Travel / displacement fee
  support `POTENTIAL_BUNDLING` screening. The prompt includes the four reviewed
  phrases and slide-specific reference IDs, including in SQL-governed mode.
  Equivalent wording/languages may match, but evidence quotes must be original
  invoice-line text. A keyword signal is not a group, threshold exception,
  commitment amount or `CAPEX_POTENTIAL_BUNDLING` primary classification.
- **Slide 3:** the 22 ARO phrases in
  [`008_seed_aro_indicators.sql`](../../sql/data/008_seed_aro_indicators.sql)
  cover five signal groups. SQL-governed screening cites active
  `ref.AROIndicator` rows and their removal/closure-context requirements.
  Generic cleaning, testing, fencing, backfill or repair wording alone does not
  establish an obligation. ARO screening supports the slide-1 ARO tag where
  justified; confirmed Nuvolo primary-category precedence remains unchanged.
- **Slide 4:** the 31 repair/maintenance/OPEX phrases in
  [`007_seed_potential_repair_maintenance_indicators.sql`](../../sql/data/007_seed_potential_repair_maintenance_indicators.sql)
  cover six groups. SQL-governed accounting and screening use
  `ref.RepairMaintenanceIndicator` and its review rules. Qualifying replacements,
  improvements and directly attributable installation costs must be considered;
  "repair", "inspection", "removal", labor or travel alone never forces OPEX.

Supporting tags can coexist, including routine-service and potential-bundling
signals on the same line. They are not additional primary categories. Every
SQL-governed tag requires the applicable supplied reference ID, its own line's
original quote, and contextual rationale; supporting quotes may use only the
same invoice. The HTML exposes these signals and their evidence independently
from the primary category and actual recorded groups.

Keyword screening alone does not enable bundle formation or sum PO commitments
with invoiced expenditure. Actual allocation-supported candidates use the
separate, explicit distribution mode below. No SQL import or deployment is
performed by these repository changes.

## Allocation-supported potential bundling (approved approach; not deployed)

**November 23 SQL handoff status (user-reported):** migration 022 returned
`APPLIED`; the distribution load reconciled to 1,378 rows (1,228 US and
150 Canada). The user subsequently confirmed the post-load validation was good.
This completes the reference-data handoff, not worker deployment or a new E2E
run. The generated load includes bounded standalone preview parts for query
editors that truncate large submissions; preview all parts before applying any.

**November 23 rehearsal readiness:** 372 targeted offline tests passed, with
one unrelated pre-existing verification-query test deselected. Read-only Blob
inventory of `landing/capex/invoices/` returned `403 AuthorizationFailure`;
the current regional files and their original allocation identifiers have not
been verified through this access path. Do not substitute the older local
four-source preview or claim a new E2E run. No updated deployment or paid model
run was started during this readiness check.

Enable `--distribution-bundling` only with `--sql-persist
--governed-sql-references`, after DBA review of migration
[`022_create_po_distribution_reference.sql`](../../sql/migrations/022_create_po_distribution_reference.sql)
and the preview-first
[`018_load_po_distribution_reference.sql`](../../sql/data/018_load_po_distribution_reference.sql)
handoff. ADF exposes `distributionBundling=false` by default; setting it true
requires `governedSqlReferences=true`. The worker fails before invoice inference
if references/schema/permissions or the potential-bundling category are not ready.

`ref.PurchaseOrderDistribution` preserves each PO/line/distribution with its
country and source-system identity, project/site/task, and source provenance.
It is PO reference evidence, **not confirmed invoice coding**. The worker writes
a run-scoped `po-distribution-snapshot.json` and rejects reference drift before
SQL persistence. It never populates invoice-coding distributions or copies one
allocation's task into a whole PO line.

The normalized line's original `sourcePoLineNumber`, optional
`sourcePoDistributionNumber` and optional `sourcePoSystem`, plus its original
PO number, constrain exact matching. Invoice-line ordinal is **not** a PO-line
number. Missing PO-line identity, multiple allocations (even with the same task),
unknown explicit distributions, incomplete task/site/project, or conflicting
suggested versus existing task require review. A unique reference match is
recorded separately from confirmed coding; it is not selected by a model guess,
description similarity or arbitrary allocation ordering. Missing invoice
allocation identifiers must be supplied from trustworthy source evidence; this
feature does not invent them or expand production intake integration.

Supported current-run invoice lines sharing task, project, site, currency,
country and source system form potential-review groups. Different tasks remain
separate even on the same PO/line/site/project. Each original line contributes
its native amount once; unallocated split lines do not enter financial totals.
Missing source quantity/unit price remains NULL, not quantity 1 or a guessed
unit price. Original source amounts and approved USD conversion evidence remain
available independently; native group totals are explicitly labeled native.

No outstanding PO commitments, project budgets, future expenditure or historical
invoice rows enter candidate totals. Groups do not establish one asset, Finance
approval, a threshold exception or a changed CAPEX/OPEX recommendation. Their
primary review category is `CAPEX_POTENTIAL_BUNDLING` only with supported recorded
membership; keyword flags alone still cannot choose it. Nuvolo precedence and
nature exclusions remain intact. Canadian financial grouping remains in review;
the POC task-routing increment does not authorize financial grouping. The NA reference does not
establish EU PO-allocation context.

Each line's matched/candidate allocations and review rationale are stored in
`capex.Assessment.PoDistributionReviewJson` with exact transactional readback and
shown in HTML independently from suggested/confirmed coding. An unresolved
allocation is **review required**, not "no potential bundle." The draft
Project/PO-line migration 021 and its load remain paused.

## EU invoice-language coverage supplied by Marie

| Country | Expected invoice language(s) |
|---|---|
| Latvia | Latvian |
| Lithuania | Lithuanian |
| Estonia | Estonian |
| Sweden | Swedish |
| Norway | Norwegian |
| Denmark | Danish |
| Poland | Polish |
| Ireland | English |
| Germany | German |
| Belgium | Dutch, French, German |
| Luxembourg | French, German, Luxembourgish, English |
| Netherlands | Dutch |

This is a supplied coverage/rehearsal checklist, not a country-to-language routing
rule or proof of deployed Translator support. Existing opt-in translation detects
the actual line language and preserves original descriptions/quotes. Multilingual
countries must not force a single source language. Verify the selected Translator
deployment supports every required language, particularly Luxembourgish, before
claiming full coverage; unsupported translation must fail visibly, not silently
use a different language/model. No new translation wiring is enabled here.

## HTML fixed-asset review output (implemented; not deployed)

The existing ADF pipeline's worker override now includes
`--html-output-base-uri https://cictaicusst.blob.core.windows.net/landing/capex/output/html`.
After inference, validation and any requested SQL persistence succeed, the worker
creates the self-contained page at:

`landing/capex/output/html/<workflow-run-id>/review.html`

It uses the final effective packages (including fresh extraction and translation,
when enabled), not stale intake line counts or older workflow output. The HTML
contains source identities, task/asset-class suggestions, recorded rationale,
original and USD amounts with conversion status/provenance, and supplied bundle
membership/rationale. It does not generate or alter classifications.

The primary output filter has exactly the seven slide-1 categories: CAPEX,
Nuvolo R&M, OPEX below threshold, OPEX by nature, CAPEX potential bundling,
CAPEX: site information missing, and ARO tag. Only `CategorySuggestion` supplies
the primary classification; legacy accounting outcome/recommendation fields are
never substitutes. Missing classification is a pending status, not an eighth
category. Region, review-state, bundle-evidence and text filters work offline.
To populate the seven-category suggestions, use the existing
`--sql-persist --governed-sql-references` mode (ADF deployment parameter
`governedSqlReferences=true`). The HTML does not backfill categories from legacy
accounting results when that mode was not used.

Canadian catalog choices, temporary assumptions and cross-catalog candidates are
shown with task evidence. The older POPA Project/PO-line load remains paused.
Deferred bundling is explicitly **not evaluated**, not "no potential bundles."
Only recorded groups are shown; HTML itself never invents or aggregates candidates.
Distribution mode additionally shows possible/selected PO allocations and explicit
allocation-review reasons; group totals include only their supported current-run
invoice members.

Each line and recorded group supports a Reviewed checkbox, Agree / Suggest
correction / Need more information, proposed category/task/asset-class changes
and notes. Feedback is scoped to the run/snapshot, stored only in the browser,
and exported as JSON/CSV with original source/line/group identities and proposed
corrections. Exports include hidden items. CSV cells are protected against
spreadsheet-formula interpretation. These are unapproved demo annotations, not
shared persistence, authenticated approval, SQL updates or automatic retraining.
Reviewers should export feedback before closing/moving the downloaded file;
browser storage may be unavailable or differ between local file locations.

Publication uses the existing worker identity and exclusive Blob upload with
`text/html; charset=utf-8` plus attachment disposition. No public hosting, SAS
token, new storage resource, new ADF pipeline or database table is introduced.
Authorized users download the page from private storage and open it locally.
Original-source links still require their existing access. The downloaded page
contains invoice data; handle it and feedback exports as controlled business data.

`batch.json` is written only after HTML upload succeeds and includes
`htmlReviewUri`, `htmlReviewSha256` and `htmlSnapshotSha256`. A render/upload error
fails the worker, records `html-failure.json` when the output store is writable,
and withholds the completion marker. SQL may already have committed; the failure
artifact records that fact. Do not retry the same immutable run or assume an HTML
failure rolled back SQL. Investigate the existing run before any new execution.
Publish the updated worker image and ADF override together; neither deployment
nor a live HTML upload is performed by this repository change.

Export a self-contained HTML source preview from an existing intake:

```powershell
python -m autarch.capex.demo_v2_review_visual `
  --intake "<local run directory>\intake.json" `
  --output "<local directory>\fixed-asset-review.html"
```

Without a workflow result, this command produces a clearly labeled source
preview: tasks and primary categories remain awaiting workflow and bundling is
not evaluated. `--output` also accepts an authorized Azure Blob HTTPS URI and
never overwrites an existing page.

To show completed English interpretations, supply
`--translation-report "<run directory>\translation.json"` from the existing
worker's opt-in `--translate-line-items` stage. The exporter checks full coverage
and that translated packages preserve all original source facts. It shows the
original description, English text, detected language/confidence and provenance.
Absent translations are marked **not run / not supplied**, never silently
assumed English. Translation failures stop the worker before matching; the
visual rejects failed or mismatched translation reports.

An optional `--workflow-result` accepts the existing direct `DemoWorkflowResult`
contract only when the successful output covers this exact intake run and every
source line. Recorded recommendations and potential bundles remain unapproved.
Use automatic worker publication for fresh-extracted results whose line
identities/counts differ from original intake. Do not substitute an older run,
synthetic fixture, or ADF review envelope.
The available local source samples are not evidence that the new NA/EU Azure
folders were inventoried or processed. This visual is not deployed Power Apps.

## Preparing translation for externally extracted line items

**Local source preparation only; not deployed or live-verified.** Standard
Azure Translator NMT is the provisional translation choice, not a new GPT
deployment. The opt-in `--translate-line-items` worker switch translates the
descriptions already supplied by intake before task/asset-class matching,
accounting and screening. It does not enable PDF extraction. Keep
`--fresh-pdf-extraction` off when consuming externally extracted line items.
Mapping the forthcoming external files into normalized packages still depends
on their agreed format; this change does not invent an extractor or file adapter.

**Sandbox configuration checked read-only on November 17, 2026:** resource
`cict-ai-cus-translator` in `cict-aisandbox-cus-rg` is provisioned successfully as
single-service `TextTranslation`, F0, Central US. Public network access and local
key authentication are disabled. Private endpoint `pe-cict-ai-cus-translator` is
approved in `cict-ai-cus-vnet/snet-pep`; its private DNS zone is linked to the
worker VNet, and the Translator A record matches the endpoint NIC address.
These are configuration checks, not a runtime connectivity/translation test.

Use the following nonsecret settings with the updated worker image and opt-in
switch at the later approved deployment:

| Setting | Value |
|---|---|
| `CAPEX_TRANSLATOR_ENDPOINT` | `https://cict-ai-cus-translator.cognitiveservices.azure.com/` |
| `CAPEX_TRANSLATOR_REGION` | `centralus` |
| `AZURE_CLIENT_ID` | Keep the existing selector for `cict-ai-cus-capex-id`; it already matches the attached identity. |

The deployed job does not yet have the Translator endpoint/region settings.
No direct or inherited resource-scope role assignment was found for its identity
during this check. Have the authorized owner grant **Cognitive Services User**
on `cict-ai-cus-translator` to `cict-ai-cus-capex-id` before testing. Do not enable
key authentication or widen public network access as a workaround. No Azure
configuration was changed, no text was submitted and no worker was deployed by
these checks. Actual job-network access and translation remain unverified.

Configure `CAPEX_TRANSLATOR_ENDPOINT` with the approved HTTPS service base
endpoint and `CAPEX_TRANSLATOR_REGION` with its resource region. Managed identity
is used by default (including `AZURE_CLIENT_ID` when set); its Translator
permissions, endpoint, private DNS/network reachability and processing geography
must be approved and tested. A resource-specific endpoint is required for Entra
authentication. If key authentication is approved instead, inject
`CAPEX_TRANSLATOR_KEY` through the secret configuration, never source code or chat.
Do not assume the global endpoint meets EU or Canadian residency requirements.

The adapter pins API `2026-06-06` and the standard `general` NMT deployment,
autodetects each description's source language and requests English only.
It retains original descriptions, structured identifiers, quantities, amounts,
currencies and source hashes. English text and language-detection scores are
separate line metadata in immutable `translated-packages` artifacts, with
`translation.json` linking the run to those packages. Detection scores are
**not** translation-quality confidence. Exact-source task matches still use
original text; translated matches feed candidate retrieval, not automatic
confidence-1 source matches. Evidence quotes must continue to use original text.

Exact duplicate descriptions across the current batch are sent once, in first-
appearance order, and mapped back to every original line with independent
translation metadata. Case, whitespace and Unicode differences are not merged.
There is no cross-run cache or inferred-English skip. The translation manifest
reports unique descriptions, reused lines and original/submitted UTF-16 code
units; these counts describe request volume, not verified Azure billing.
All descriptions are validated before any translation request. A failed
translation produces batch-scoped failure evidence identifying the affected
packages and publishes no translated-package artifacts or completion marker.

Unsupported languages, service failures, malformed responses or missing line
translations stop processing with explicit errors; there is no silent fallback
to untranslated assessment. Translation is off by default. Offline mocked tests
verify mechanics only: validate French Canadian and actual European terminology
with bilingual reviewers when the extracted lines arrive before demo acceptance.

See [Translator overview](https://learn.microsoft.com/azure/ai-services/translator/text-translation/overview)
and [API contract](https://learn.microsoft.com/azure/ai-services/translator/text-translation/2026-06-06/translate-api).

## Nuvolo purchase-order handling

**Local source changes only; not deployed or live-verified.** Nuvolo requires
`FWKD` anywhere or the `FFX` prefix (after leading whitespace) in an original
**purchase-order field**, including Customer PO. Both are case-insensitive. A source
system named Nuvolo, a generic Work Order Number, invoice number, filename or
description mention alone does not qualify. Translations are not PO evidence.
ABBYY's `Purchase Order` CSV-link column is not a purchase-order number.

For externally normalized input, retain the original value separately, for
example `"sourceReferences": {"Customer PO": "FWKD7819574"}`. Actual POPA
`poNumber` values remain unchanged. JC invoice rows retain their original
`sourcePurchaseOrder`; unrelated/non-invoice ledger rows are not evidence.
An unambiguous supported reference produces text `7819574`, preserving leading
zeros where present. Repeated copies of the same reference are not conflicts.
Malformed or conflicting FWKD/FFX PO references produce explicit Nuvolo review
reasons and a risk flag, but no guessed work-order number. FWKD anywhere in a
PO still qualifies for the Nuvolo category, even if its numeric part cannot be
accepted. Marker detection and strict numeric work-order validation are separate.
FFX must be a prefix, not a mention later in the PO. An alphanumeric reference
such as `FFXP0011831` qualifies for classification but does not become a guessed
digits-only work-order number; its original value and review reason are retained.

Every line's assessment carries the source-derived `nuvoloRiskFlag`, including
non-model reference/extraction-review paths. The review handoff includes original
PO evidence and diagnostics. This flag does **not** force OPEX, establish routine
maintenance or change accounting. The business clarification received November
17, extended November 20 to include the FFX prefix, confirms qualifying
original PO/Customer PO evidence is sufficient for
`NUVOLO_RM`, without extra repair/maintenance keywords. It is the sole primary
category for those lines and wins when ARO also applies. Retain ARO evidence
for review, not as a second primary category. Other category precedence and
the wider single-category schema/UI redesign are not changed here.

The seven listed categories are the current business taxonomy: CAPEX,
Nuvolo R&M, OPEX below threshold, OPEX by nature, CAPEX potential bundling,
CAPEX: site information missing, and ARO tag. The slide's "nine" count is stale:
leased-site and OPEX-to-CAPEX categories were removed with the OPEX input
population. Do not recreate them or suppress valid OPEX recommendations for
lines in the remaining input population. Bundling still requires authoritative
site/project/task context and remains deferred in the current governed worker.

Before deploying this rule, have the approved DBA preview and apply
[013_apply_nuvolo_category_precedence.sql](../../sql/data/013_apply_nuvolo_category_precedence.sql)
to align the existing SQL category criteria. Its default `@ApplyChanges=0`
previews only; set it to `1` only after review. It adds no categories or tables
and does not rewrite historical assessments. This data update has not been run.

For the existing SQL demo, the two physical fields already exist in migration
009: `prep.Invoice.NuvoloWorkOrderNo` and `capex.Assessment.NuvoloRiskFlag`.
The DBA permission-only prerequisite is
[020_grant_nuvolo_evidence_write_access.sql](../../sql/migrations/020_grant_nuvolo_evidence_write_access.sql).
The user reported `NUVOLO_EVIDENCE_WRITE_ACCESS_GRANTED` on November 17, 2026;
this permission change has not been independently rechecked. The worker changes
remain undeployed. No new tables are required. Intake/source loading must preload the real invoice
row; runtime never invents missing headers or creates an incomplete invoice.
Canonical work-order updates, assessment flags, evidence and review import are
read back and committed in the same transaction. Missing source rows, conflicting
stored numbers or readback failures roll back the handoff. Unresolved incoming
references never clear an existing stored number.

## Current USD policy and F27 run: independently verified

**Source update, not yet deployed:** The user has now confirmed the independent
invoice-line USD total as the assessment basis for ungrouped assets. The updated
worker recommends CAPEX at or above the active USD 1,000 threshold and OPEX below
it for capitalizable-nature lines, even without unit prices or site/project data.
Context-qualified never-capitalize exclusions and expense nature take precedence:
a high amount never overrides an established exclusion. Unresolved nature or
missing policy/approved FX for capitalizable lines still requires REVIEW.
Bundling and site/project exceptions remain deferred. A new build/publication
and independently verified run are required before presenting these decisions
as live results. The actual cj1f run below retains its original REVIEW outcomes.

Use ADF RunId **`d2338474-deb4-11f1-9bee-ac00f903ed42`** for this walkthrough.
Immutable worker `cj1f` (`35fc7cbff7b0bee8974a20566c957c0482cc34f6f25d1d552d1c370461c182db`)
was published through image-only deployment `capex-usd-budget-cj1f`.
ADF and worker `capex-task-determination-proof-4rznasm` succeeded. Independent
read-only verifier `capex-task-determination-proof-ouxnqdz` passed both
`ADF_SQL_REVIEW_VERIFIED` and `USD_SOURCE_AND_SQL_AMOUNTS_INDEPENDENTLY_VERIFIED`.
The original saved job, networking and RBAC were not changed.

1. In ADF Monitor, open this exact completed RunId. All four original sources
   and ten invoices were processed using GPT-5.1. Original source hashes,
   immutable artifacts, regional stores and committed review handoff reconcile.
2. Run `sql/validation/present_capex_adf_demo_run.sql`, changing its first
   RunId declaration to this ID. Show 21 NA task rows and eight EU asset-class
   rows. Fifteen NA rows resolve: six `5220A` / `SHELVING`, nine `0007` /
   `ENVIRONMENTAL`; six remain unresolved. Six EU lines resolve. Classification
   suggestions are separate from accounting recommendations.
3. Show the 29 `capex.InvoiceLineAmount` rows and their assessment join. Original
   source currency, unit cost and line amount are retained; missing unit costs
   stay missing. Twenty-one USD lines use identity conversion, seven DKK lines
   use 0.1558 USD/DKK and one EUR line uses 1.1662 USD/EUR. Example from actual
   invoice `JC2000A07465:2001069567`: DKK 38014.39 becomes USD 5922.6419620000.
   The EUR 16123.79 line becomes USD 18803.5638980000. Conversion arithmetic and
   every SQL amount/provenance record were checked independently.
4. Explain the active manual-derived USD 1000 expenditure threshold, with the
   joint USD 300/site and USD 30000/project exception. Policy begins 2026-04-27;
   F27 rates apply inclusively through 2027-04-25. This does not establish an
   assessed asset/expenditure unit or complete project/site expenditure in
   this historical worker's decision basis; the subsequent user-confirmed
   invoice-line source update has not changed these stored results.
   **All 29 accounting recommendations are REVIEW, not approved CAPEX or OPEX.**
   No primary outcome category is asserted. All lines were screened, with zero
   repair/ARO flags in this run. Bundling remains deferred, not a negative finding.

Ten review documents and one handoff were committed; human approval is false and
ERP writes are zero. This demonstrates source-preserving budget FX and governed
review, not complete automated capitalization or project-exception approval.
The 157-test regression selection and production typing passed. A live acceptance
failure on zero-valued scientific-notation JSON was corrected with exact
fixed-point serialization; prior runs were not overwritten.

## Historical and reference walkthroughs (not the current USD run)

The material below retains prior demo iterations and their original assumptions.
Do not use their native-unit thresholds, OPEX counts, missing-FX statements or
historical RunIds to describe the current USD-policy run above.

Task-label correction requested after checking the first run: NA
`task.TaskSuggestion.assetClassCode` and its computed `SuggestedAssetClass`
must contain the selected `TaskMaster.description`, **not** either asset
category. For example, taskCode `5220A` keeps that code and displays `SHELVING`,
not `STORE EQUIPMENT`. EU asset-class codes remain unchanged. The earlier
`d6ca5111-e1ab-4f6f-b186-454fad2b1d40` run contains the old mapping and must
not be presented as corrected. The code correction passes task/native SQL,
governed-policy and ADF integration tests, and the three changed producers pass
Pyright using the tested interpreter. Refreshed Azure authorization succeeded
without network or role changes. Corrected immutable build `cj1d` was published
through deployment `capex-task-description-cj1d` on November 12 UTC. Its image is
`732f6f5de821b8db8a8515c9003a39b1dac479b7125c574a69c93dfbbc83a0a1`.
The image-only pipeline update passed official validation and live readback;
the saved job remains unchanged. Fresh ADF RunId:
`c2071ca2-de3b-11f1-9fad-84b1e26420af`. ADF and its named worker
`capex-task-determination-proof-abfn7lu` succeeded. Independent read-only verifier
`capex-task-determination-proof-hdnq1mi` also succeeded, including the general SQL
guard that every selected NA task label equals its published TaskMaster description.

### Historical task-description run: verified results before USD correction

- Four original sources, ten invoices, 29 actual lines: 21 NA task suggestions,
  eight EU asset-class suggestions and 29 assessments. Original-source hashes,
  regional stores, immutable JSON, committed SQL and GPT-5.1 stages reconcile.
- Actual SQL label readback: six `5220A` rows show `SHELVING` in both
  `assetClassCode` and `SuggestedAssetClass`; nine `0007` rows show `ENVIRONMENTAL`.
  Six NA rows have no resolved task code or label. The corrected label mapping
  does not force a task selection when the model cannot resolve a governed code.
- Six EU lines have resolved asset classes. All 29 lines were screened; this run
  has zero repair/maintenance or ARO flags, zero bundle groups/decisions, and nine
  primary categories (`OPEX_BELOW_THRESHOLD`). Bundling remains deferred.
- Actual accounting results: zero CAPEX, nine OPEX, 20 REVIEW. These are model
  recommendations under the disclosed SQL demo rules, not finance approval.
  Model results differ from the earlier run; do not imply this was only a SQL
  relabeling or that all earlier classifications were preserved.
- Ten review documents and one imported handoff reconcile. Human approval is
  false and ERP writes are zero. Independent acceptance completed on November 12
  UTC with `READ_ONLY_SQL_GOVERNED_ADF_VERIFICATION_COMPLETED`.

Earlier SQL-governed publication status: published; its ADF run and worker succeeded,
but it contains the reported task-label mapping defect.
Independent acceptance was blocked for that historical run. The corrected run
above has now passed independent acceptance; keep the run identities separate.

**ADF itself:** the existing pipeline and activities were retained. Published a new
immutable worker-image digest in its execution override and explicitly enabled
`governedSqlReferences`. The existing processing opt-in remains required.
Classification, accounting, screening and category selection run inside the
worker; they are not new boxes in ADF Monitor. Their individual model calls
appear in same-run `capex.LlmShowcaseRun.EvidenceJson`.

**Why:** earlier processing did not consume all the newly populated policy
tables or populate the primary assessment category. Source-format routing also
replaces the filename-prefix convention, so regional classification is explicit.

Suggested narration:

1. "These four original files contain ten invoices. The two North American
   ZIP sources use TaskMaster and write task suggestions. The two European
   workbooks use assetClassMaster and write asset-class suggestions. European
   codes are never substituted with US task codes."
2. "GPT-5.1 considers the invoice context alongside the SQL policy tables.
   Never-capitalize keywords are not blanket bans: their applicability rules
   matter, particularly for renovations, replacement and installation."
3. "The assessment holds three separate things: the CAPEX/OPEX/REVIEW
   recommendation, a primary slide-category suggestion when supported, and
   independent repair/maintenance and ARO review flags. A potential maintenance
   signal is not automatically an expense conclusion."
4. "ARO means evidence warrants later review. It does not mean we established
   an obligation, calculated a liability, or posted anything to the ledger."
5. "The current SQL thresholds are labelled unapproved synthetic demo values.
   We preserve that label. They specify native unit cost, so missing prices
   remain missing and may require Review. We do not invent quantities, use
   exchange rates, or silently substitute a line total."
6. "Bundling is deliberately deferred. Empty bundle tables are not a model
   finding that no bundling potential exists. The bundling category is disabled
   for this demonstration."
7. "Everything shown belongs to one ADF RunId. We reconcile its original
   sources, actual extracted lines, model evidence and persisted SQL results.
   A completed workflow can contain legitimate Review recommendations."

Not changed: original invoices, historical results, prepared invoice packages,
saved Container Apps job definitions, network/firewall settings, RBAC, or ERP.
Do not run a reset or combine totals from different workflow runs.

## Earlier run: label defect confirmed; do not present as the corrected rerun

- Deployment `capex-sql-governed-cj1c` succeeded at 21:50 UTC on November 11.
  Published image SHA-256:
  `ee6cd5650e97e9377002df37600e5922ddbd3ff3b16893d8977b56077cf16648`.
  Live readback preserves the previous pipeline definition except its worker
  image and governed-SQL option. The saved job is exactly unchanged.
- ADF RunId: `d6ca5111-e1ab-4f6f-b186-454fad2b1d40`.
  ADF succeeded at 22:02 UTC; its named worker
  `capex-task-determination-proof-c2m3cd3` succeeded at 22:01 UTC.
- The completed worker's existing Log Analytics summary reports four sources,
  ten model-processed invoices and 29 actual lines: 21 NA task-suggestion rows,
  eight EU asset-class rows and 29 assessments. It reports 20 resolved task
  codes, six resolved asset classes, 11 primary categories and screening of all
  29 lines. There are ten review documents and one imported review handoff.
  These are worker-reported committed counts, not a separately executed SQL
  acceptance result.
- Accounting reports **0 CAPEX, 11 OPEX and 18 REVIEW**. Do not promise a positive
  CAPEX example from this run. The actual SQL unit-cost rules, missing facts
  and evidence requirements govern the outcome; do not lower thresholds,
  invent prices or restore line-total proxies to force capitalization.
  A null primary category may legitimately accompany accounting Review.
- The worker reports zero supported ARO signals and zero bundle decisions/groups.
  ARO screening is not a liability conclusion; bundling was deliberately deferred.
  Results remain `REVIEW_REQUIRED` / `AWAITING_ANALYST`, with no human approval
  or ERP writes.

### Remaining acceptance action

The read-only independent verifier could not start: both REST and the standard
CLI returned `JobStartOverrideAuthorizationFailed`, requiring
`Microsoft.App/jobs/write`, although the effective-permissions listing appeared
to include it. No permissions or resource settings were changed to bypass this.
Direct replica logs were unavailable (`No replicas found`); the completion summary was recovered
from the environment's explicitly configured Log Analytics workspace.

Restore the existing authorized job-override access, or have the SQL colleague
run the two read-only queries below. In **each** query, change only its first
declaration to:

```sql
DECLARE @WorkflowRunId nvarchar(128) = N'd6ca5111-e1ab-4f6f-b186-454fad2b1d40';
```

1. [`validate_capex_adf_demo_run.sql`](../../sql/validation/validate_capex_adf_demo_run.sql)
   must finish with `ADF_SQL_REVIEW_VERIFIED`.
2. [`present_capex_adf_demo_run.sql`](../../sql/validation/present_capex_adf_demo_run.sql)
   exposes the actual category/flag values, per-invoice coverage and accepted
   model stages for the demo.

No additional tables or imports are currently requested. Do not reset or rerun
the invoice workflow merely to work around this separate verification blocker.

Read-only private-network execution `capex-task-determination-proof-4lh8zrn`
verified the two NA ZIPs, two EU workbooks, all seven reference tables and the
migration-018 assessment/category columns. Counts: 761 task entries, 79 EU asset
classes, three thresholds, three contextual exclusions, 31 maintenance indicators,
22 ARO indicators and seven outcome categories. Do not rerun imports or reset
tables to execute a fresh workflow. Preserve prepared packages and historical rows.

The new worker requires `--sql-persist --governed-sql-references`.
It reads and snapshots SQL policy inputs, screens with SQL indicator rules,
and recommends an enabled category after accounting and independent flag screening.
It rejects changed policy data before committing. The new image and validated
ADF publication are live; same-run independent readback remains required before
claiming final SQL acceptance.

**Historical published-worker limitation:** the threshold rows observed in the
earlier private-network verification were explicitly unapproved
synthetic demo unit-cost rules, not approved manual-derived local thresholds.
That older worker did not perform budget FX conversion. The repository's
USD-only workflow described above no longer accepts those native-unit rules as
a fallback; it requires applicable USD policy and approved effective budget rates.
Do not describe an older published run as exercising this undeployed change.
The demo-run date is the disclosed policy-effective-date basis, not approval of
historical booking treatment. Bundling is deferred, not a negative finding.

## SQL presentation order: what each table proves

Use ONE completed `WorkflowRunId` throughout. Never use unfiltered table totals
or combine favorable results from different runs. Source file count, invoice
count and invoice-line count are different: four files represent ten invoices,
with multiple lines for Bruegmann and Kimley-Horn.

Run [`present_capex_adf_demo_run.sql`](../../sql/validation/present_capex_adf_demo_run.sql)
after changing only its first run-ID declaration. It provides the summary,
per-invoice coverage, source manifest, warnings, linked task/accounting rows,
conditional policy assumptions, bundling and model-call evidence.
Then run
[`validate_capex_adf_demo_run.sql`](../../sql/validation/validate_capex_adf_demo_run.sql)
with that same ID for reconciliation. Both are read-only and now require the
EU/tag migrations above.

### EU classification and potential tags

For original XLSX sources, show `ref.assetClassMaster`: 79 real EU
asset classes with 869 preserved account mappings from the supplied workbook.
Then show `task.assetClassSuggestion`, **not** `task.TaskSuggestion`, for those
invoice lines. The shared `capex.Assessment` links by `AssetClassSuggestionID`
and retains `SuggestedAssetClassCode`; original NA ZIPs keep task links.
Review/null remains legitimate when source evidence does not justify a code.

After migration 018, show `capex.Assessment.RepairMaintenanceFlag`, `AroFlag`
and `PotentialTagsJson`. The two flags no longer live on suggestion tables;
legacy tag JSON and potential-bundling metadata remain there for compatibility.
Show the potential flags alongside their reasons and original source quotes.
Multiple tags are allowed. NULL means not screened; false/`[]` means screened
with no supported signal. These are review aids, not final classifications.
Existing assessment/bundle tables still hold the actual bundling proposals;
the keyword tag does not create another bundle engine or approve a group.
ARO is marked for later review only: no obligation or liability is calculated.
The reporting manual is not an approved runtime accounting rule set.

`ref.AssessmentOutcomeCategory` holds the seven slide labels and guidance,
with potential bundling disabled for this demo. `CategorySuggestion` references
that catalog separately from the CAPEX/OPEX/REVIEW recommendation; the older
`CapExOpExSuggestion` computed alias is retained. The governed mode asks GPT-5.1 for a primary category constrained by the enabled
catalog, actual accounting result, Nuvolo provenance and supported ARO evidence.
Null with a reason remains correct when none of the seven categories applies.
An independent flag is retained even when another primary category is selected.

### Main walkthrough: these are the relevant current stores

| Order | SQL object | What to show and say |
|---|---|---|
| 1 | `ref.TaskMaster`, exposed through the **view** `pub.v1_TaskMaster` | The real, published task/category catalog: codes, descriptions, categories and region. The worker checked 761 active US entries against its pinned snapshot. "The model suggests existing codes; this is not a physical-asset register or an approved European mapping." The worker reads the view, not an invented task list. |
| 2 | `mvp_review.imports` | One committed run envelope, keyed by `run_id`. Expand `payload` for the four-file manifest and hashes, ten invoice packages, normalized source lines, extraction warnings, policy snapshots and results. "This ties the source evidence and recommendations to one ADF run." It is a persisted handoff, not proof that an analyst reviewed it. |
| 3 | `mvp_review.documents` | Per-invoice document identity, hash and stored source-document bytes. "We can trace each invoice back to the original evidence." Ten invoice records do not mean ten distinct input files; several invoices share a workbook source. Avoid dumping binary content in the presentation. |
| 4 | `task.TaskSuggestion` / `task.assetClassSuggestion` | Original NA ZIPs receive TaskMaster `taskCode`; EU XLSX sources receive `assetClassCode` from `ref.assetClassMaster`. Show line identity, resolution/confidence/rationale; filter `correlationId` to the ADF RunId. Null/Review is explicit uncertainty, not a fabricated mapping. |
| 5 | `capex.AssessmentRun` | The accounting run header, keyed by `WorkflowRunId`, with timestamps, provenance and run counts. "This is the assessment execution record, not an individual CapEx/OpEx recommendation or a finance approval." |
| 6 | **`capex.Assessment`** | **The CapEx versus OpEx suggestions.** Show line identity, `TaskSuggestionID` or `AssetClassSuggestionID`, `SuggestedAssetClassCode`, nature, recommendation, outcome basis, threshold, rationale, missing inputs and model provenance. "Capitalizable by nature can still mean OpEx below the demo threshold." Link to the corresponding suggestion and distinguish model-backed advice from classification/accounting exceptions. |
| 7 | `capex.BundleDecision` | No rows for the current governed run: bundling is deferred. This is not a model `NO_BUNDLE` finding. Historical runs may have dispositions; never mix them into this presentation. |
| 8 | `capex.BundleCandidateGroup` | Candidate group identity, combined value, task or EU asset class, site/project, disposition and rationale, **if a supported group exists**. "These are proposals, not approved assets." Zero rows is legitimate when the invoices lack a governed common asset/site/project relationship. |
| 9 | `capex.BundleCandidateMember` | The exact invoice lines belonging to a proposed group. "This is how we trace a combined proposal back to its contributing invoices." It should also be empty when there are no groups. Never force a positive bundle merely to populate these tables. |
| 10 | `capex.LlmShowcaseRun` | Same-run model deployment, status, response counts, hashes and `EvidenceJson`. Expand `calls` for task/EU asset classification, SQL-governed accounting, potential-tag screening and primary-category suggestions; PDF calls are separate in `extractionCalls`. Show the SQL reference snapshot hash and original unapproved threshold labels. No bundle model call is made. Actual model calls do not certify business correctness. |

An optional published reporting **view**, `pub.v1_Assessment`, flattens parts
of the assessment/bundle data. It is not another processing stage or another
set of recommendations. The presenter query uses native tables so the
conditional basis and direct task linkage are visible.

### How the model decides "capitalizable"

The accounting request contains the source/validated invoice package, proposed
task and asset category, a pinned policy snapshot and application-computed
line constraints. GPT interprets the expense's nature from that supplied
context; it does not browse SQL or independently query the reference tables.

`NatureResult=CAPITALIZABLE` means potentially capitalizable **by nature**,
not an approved CapEx outcome. The separate `Recommendation` also accounts
for the supplied monetary policy: capitalizable equipment below the applicable
demo threshold can receive an OpEx recommendation. Routine repair/maintenance
or never-capitalize signals must not produce a CapEx recommendation.

The worker reads the published TaskMaster for task suggestions. It does **not**
currently read SQL threshold, exclusion, maintenance, PartMaster, Project,
Site or PO tables as accounting inputs. Thresholds come from the supplied
policy snapshot. The snapshot explicitly records that operational nature
rules are unapproved and the nature-rule library is not supplied. Model
interpretation is therefore conditional advice, not a fully governed
accounting rule-engine result. Code checks response consistency and threshold
arithmetic; that does not independently certify semantic accounting judgment.
Use same-run `capex.LlmShowcaseRun.EvidenceJson` to inspect the exact inputs
and response behind `capex.Assessment`.

### Three disclosures to say while showing the results

1. **Real inputs:** original invoices/workbooks and the checked TaskMaster.
   Missing quantities, unit prices, asset identity and Site/Project mappings
   are not fabricated.
2. **Demo policy/context:** explicitly unapproved thresholds of USD 1,000,
   EUR 1,000 and DKK 7,500, with no FX conversion; US task catalog use across
   regions is a demo reference, not a governed mapping. A missing unit price
   remains null. Where used, the source line amount is an explicitly labeled
   **conditional expenditure proxy**, not a printed unit price.
3. **Recommendations, not approvals:** inspect `OutcomeCategory` and
   `Rationale`, not just `Recommendation`. Kimley's actual archive header can
   corroborate USD separately from a missing PDF currency value. This does
   not waive arithmetic/source validation. Power Apps review and ERP actions
   remain future work.

### Supporting schema: explain as architecture, not current-run evidence

These are repository-defined supporting objects. Do not imply that this ADF
worker populated them, that their business data is approved, or that a table's
existence proves the corresponding integration is complete. If an audience
member asks to inspect them, establish their actual live contents separately.

| Objects | Talking point and current boundary |
|---|---|
| `prep.InvoicePackage`, `prep.InvoiceLine`, `prep.InvoiceDataQualityWarning` | Operational normalized-invoice storage and data-quality warnings for the earlier SQL intake path. Current ADF reads the pinned Blob sources and retains its run's packages/evidence in Blob plus the SQL handoff; do not promise fresh ADF rows in these tables. |
| `pub.v1_InvoicePackage` (**view**), `prep.InvoiceOutbox` | Earlier published ready-package contract and intake publication queue. Not the current ADF-to-Container-Apps start mechanism. |
| `prep.Invoice` | Structured invoice-header integration model. Do not substitute historical rows here for the current run's source manifest/document evidence. |
| `prep.PurchaseOrder`, `prep.PurchaseOrderLine` | Intended PO/line linkage and coding/project/site context. The current demo does not invent a PO match or an authoritative asset relationship from a printed identifier alone. |
| `prep.Project`, `prep.Site` | Governed project status, budget, bundling scope and site context needed for stronger business decisions and applicable grouping. Schema existence is not proof that invoices have validated mappings. |
| `ref.CapitalizationThreshold` | Intended governed regional/currency policy reference. The current conditional demo uses disclosed policy snapshots; do not describe them as approved rows read from this table. |
| `ref.NeverCapitalizeException`, `ref.RepairMaintenanceIndicator` | Intended governed exclusion and repair/maintenance signals. Explain these policy concepts without claiming a live reference-table integration that the current run did not perform. |
| `ref.PartMaster` | Intended versioned vendor/part-to-task mappings and their confirmation/conflict status. Better governed mappings are a future way to reduce ambiguous suggestions; the demo does not fabricate approved part mappings. |
| `prep.CodingDistribution` | Existing approved invoice coding/distribution model. It is not where the current worker stores proposed CapEx/OpEx advice. |
| `review.ReviewCase`, `review.ReviewDecision` | Future analyst case and decision records. Real analyst review/audit and the Power Apps experience are explicitly deferred. |
| `review.BundleDecision` | Human bundle decision model, distinct from current **model** decisions in `capex.BundleDecision`. No automated human approval is claimed. |
| `review.ApprovedCoding` | Future approved coding output, not the current recommendation table. |
| `review.POPAHandoff`, `ops.Outbox` | Intended downstream handoff/outbound delivery. Do not claim ERP/POPA submission; the current worker performs no ERP writes. |
| `mvp_review.decisions` | Versioned review-decision store available to the separate review/API path. The current ADF worker commits pending handoffs/documents, not real analyst decisions. |
| `mvp_batch.runs`, `mvp_batch.checkpoints`, `mvp_batch.attempts` | Separate batch/restart/checkpoint implementation stores. ADF's current single-job path is tracked by ADF execution, immutable run artifacts and native assessment/model tables; do not require these stores to be populated for this flow. |

**Suggested story:** real source evidence -> real reference catalog -> proposed
task -> conditional CapEx/OpEx advice -> per-line bundling evaluation ->
traceable SQL persistence. Then show the future review/approval/handoff boundary.
Spend most of the presentation on task suggestions, `capex.Assessment` and
`capex.BundleDecision`; supporting schema is an appendix, not evidence that
every production integration is already implemented.

## Historical baseline: November 11, 14:56 UTC

**Current scope ends at SQL persistence.** Power Apps analyst review/audit is
a later phase, explicitly deferred by the user. Pending review records do not
mean a Power App or actual analyst action has been delivered.

The actual ADF-to-model-to-SQL flow now completed:

| Evidence | Observed value |
|---|---|
| ADF RunId | `4156fe29-9f0a-42cb-8cb3-ce96cf82f6bb` |
| ADF status | Succeeded; `2026-11-11T14:51:38.5436945Z` to `2026-11-11T14:55:39.5295244Z` |
| Exact worker execution | `capex-task-determination-proof-q4l3jjl`, Succeeded |
| Image | ACR cj14, `e843176c81a289f68322fb64ab9c210ec76241f604747f6a12b0bcaaaa6f7e7a` |
| Inputs | Four real files, ten invoice packages, seven excluded ledger records |
| Persisted lines | 29 task rows and 29 linked accounting assessments |
| Actual model requests/responses | 5 / 5: two PDF extractions, one task request, one accounting request, one batch bundling request |
| Model-backed coverage | Bruegmann: eleven extracted lines; other nine packages: eighteen non-model Review lines |
| Accounting recommendations | 0 CapEx, 0 OpEx, 29 Review; eleven model-backed, eighteen reference/extraction exceptions |
| Task/nature outcomes | Zero resolved task codes; model classified eleven lines as CAPITALIZABLE nature, not approved CapEx |
| Bundling | Eleven persisted model `NO_BUNDLE` decisions; zero groups/members |
| SQL proof | `ADF_SQL_REVIEW_VERIFIED`: ten documents, 29 task/assessment lines, eleven model bundle decisions, eighteen non-model Review lines |
| Independent verifier | `capex-task-determination-proof-bmutu5m`, Succeeded; all three real model-stage responses and presenter queries verified |
| Final marker | `MODEL_WORKFLOW_COMPLETED`, `REVIEW_REQUIRED`, SHA256 `c81531cc0e78e7cf11433333b9ee2b11dcfc84c0812d7b846bcf98459977112c` |
| Production actions | No human approvals and no ERP writes |

**Do not turn this into a positive-result claim:** the model actually ran the
task and accounting stages, but the observed recommendations remain Review.
Do not say that all invoices received an assigned task code or that this run
produced CapEx/OpEx approvals. A green run proves technical completion, not
that missing business evidence has been resolved.

**Why every recommendation is Review:** Bruegmann's model-backed lines have
capitalizable nature, but task codes remain unresolved and policy settings are
unconfirmed demo assumptions. Kimley-Horn is blocked by missing extracted
currency evidence; the eight workbook packages lack matching regional/native
references. These are different reasons, not twenty-nine copies of one
technical failure.

### The five-screen presentation

1. **Storage inputs:** show both PDF archives and both workbooks. Say:
   "These invoices are real. Four files represent ten invoice packages."
2. **ADF Monitor:** open the exact RunId above. Explain discovery/opt-in,
   safe job start, named-execution polling, and completion-marker checks.
   Say: "ADF orchestrates; the three model stages run inside the worker."
3. **Run artifacts:** show `intake.json`, a PDF extraction audit,
   `reference-exceptions.json`, `llm-evidence.json`, and `batch.json`.
   Both PDF dates are now extracted correctly. Bruegmann's incomplete
   adjustment evidence is retained as a provisional warning. Kimley-Horn
   still lacks extracted currency evidence and is blocked. Eight workbook
   packages still lack matching regional/native-currency references.
4. **SQL results:** run
   [`present_capex_adf_demo_run.sql`](../../sql/validation/present_capex_adf_demo_run.sql),
   changing only its first `@WorkflowRunId` declaration to this completed RunId.
   Its result sets show the source manifest, warnings, linked task/accounting
   rows, bundle decisions/groups, real model-stage counts and demo policy.
   Then run
   [`validate_capex_adf_demo_run.sql`](../../sql/validation/validate_capex_adf_demo_run.sql)
   for the same RunId to demonstrate reconciliation. Neither query creates
   tables or changes data.
5. **Current limits / next phase:** say:
   "The recommendations are unapproved. Currency/reference gaps, unresolved
   task mapping and absent governed asset context produce explicit Review or
   no-bundle results. Power Apps review and any downstream ERP action are
   future work."

### What is real, dummy and still to build

- **Real business inputs:** the original invoices/workbooks and SQL
  `pub.v1_TaskMaster` (761 verified entries). No fabricated invoice amounts,
  dates, FX rates, Site/Project IDs or task codes were inserted.
- **Dummy/demo assumptions:** the supplied USD policy snapshot, including
  the proposed USD 1,000 unit threshold and unapproved business rules.
  Any separate synthetic positive-bundle example must be labeled separately.
- **Actual execution, not canned responses:** ADF/job execution, GPT
  requests/responses, model rationales, SQL writes and document hashes are
  genuine. Their outputs are *demo recommendations*, not approved accounting.
- **Explicit demo behavior:** this publication sets
  `pdfRecommendationMode=provisional-demo`. Missing date, quantity/unit-cost
  or adjustment details may remain visible warnings when reliable core
  evidence exists. Strict is still the CLI/template default. Low confidence,
  missing currency/core evidence and inconsistent known arithmetic remain
  hard blockers. No warning is silently converted into a source fact.
- **Still needed:** verified currency evidence for Kimley-Horn; governed
  European task/native-currency policies; better validated task retrieval/
  domain mappings; approved accounting policy; verified mapped Site/Project/
  physical-asset context; Power Apps with authenticated decisions/audit;
  approved downstream integration and production operational validation.
  Printed source identifiers are not automatically a governed asset mapping.
- **Not in this increment:** invoice parallelism and Azure OpenAI Batch API.
  This is one batch worker with sequential invoice calls, multiple lines
  per invoice prompt and a final cross-invoice bundling call.

The shared model layer still contains legacy fixture terminology in some
prompt/evidence references. Use the actual source hashes, manifest and ADF
provenance to identify this original-source run; do not describe the real
invoices as synthetic because of those inherited labels. Production
provenance terminology should be cleaned up before release.

## Required disclosure: real inputs versus demo data

### Demo intake gates versus production intake

`SelectEuropeFiles` and `SelectNorthAmericaFiles` select direct files without a
filename allowlist. `RequireInvoiceSources` requires at least one file across
both regional folders. The worker validates supported source formats and
duplicate identities before publishing intake. ADF discovery is a preflight,
not a pinned delivery manifest: the worker records the actual source URIs/hashes
it reads. Historical four-file counts elsewhere in this script describe past
rehearsals, not expected counts for a new regional batch.

### What StartJob hands off to the worker

`StartJob` starts one execution of the existing Container Apps Job using the
pinned execution-override image, input/output locations, reference hashes,
processing options and ADF RunId. The saved job's historical name does not
describe the entire worker's current capability.

Inside that execution, the worker verifies SQL TaskMaster/access, normalizes
the four sources into ten invoice packages, extracts/validates original PDFs,
retrieves task candidates and obtains validated GPT task suggestions, obtains
accounting recommendations, evaluates cross-invoice bundling, then atomically
persists the native results and evidence in SQL. It publishes the completion
marker last, after successful persistence/readback. Missing facts remain
visible; conditional demo advice is not finance approval.

`StartJob` does not synchronously perform those stages itself. It obtains the
named execution identity; later ADF activities poll that exact execution and
check the marker. No ERP posting or analyst approval occurs inside the worker.

State this at the opening and again before showing recommendations:

> The original invoices and the source TaskMaster are real Circle K business
> inputs. Everything else we supply as business data for this demonstration
> is dummy/demo data, including policy settings, thresholds, supplemental
> context and synthetic examples. The generated suggestions, assessments,
> bundle proposals and analyst actions are demo/test outputs, not approved
> accounting decisions or production transactions.
>
> The Azure execution, source hashes, SQL persistence and audit records are
> genuine evidence of what this demo actually did. They are not fabricated
> results. We do not change the invoices or invent missing source facts.

| What the audience sees | How to label it |
|---|---|
| Original PDF invoices and selected invoice rows in the two workbooks | Real source inputs; retain the original files and hashes. |
| Published SQL `pub.v1_TaskMaster` and its checked catalog snapshot | Real source task/category catalog; the live worker must verify it against the pinned reference before inference. Not a physical-asset register. |
| Accounting policy, USD threshold and any added business context | Dummy/demo assumptions, not approved Circle K policy or verified business facts. |
| Task suggestions, CapEx/OpEx assessments, bundle proposals and review actions | Demo/test outputs generated or recorded during the demonstration; not posted or approved financial decisions. |
| Separate positive-bundle example | Entirely synthetic; never mix its amounts, context, RunId or counts with the real invoices. |
| ADF/job IDs, model-call evidence, persisted rows and analyst audit | Actual demo execution evidence; show only observed, same-run results. |

Missing Site/Project, asset identity or regional policy stays unresolved. Do
not insert dummy context into the real-invoice run to force a desired outcome.
If showing a supplied dummy context example, keep it in the separately labeled
synthetic exhibit.

## Read this before presenting

The current ADF-to-SQL evidence is recorded above. Older preparation and
failure records below are historical, not the current readiness state.

### November 11 approval and continuation

Ehsan approved the UAMI approach. A live read confirmed Container Apps Jobs
Contributor assigned to UAMI principal `cf7d7929-5beb-426b-bd19-493c5c0c506d`
at the existing proof-job scope. Following refreshed PIM sign-in and completed
official validation, both approved Incremental deployments succeeded on
November 11: `capex-adf-uami-identity-20261111` and
`capex-adf-uami-pipeline-20261111`.

The approved configuration is deployed from
[`capex-adf-identity.bicep`](../../infra/data-factory/capex-adf-identity.bicep)
and the existing pipeline template's opt-in `armCredentialName=cred_capex_uami`.
It retains the system identity, current factory properties/tags, Blob linked
service and saved jobs. Only ARM Web activities switch to the UAMI.

Live readback verified the retained system identity, attached existing UAMI,
`cred_capex_uami` resource ID, and all three ARM activities' UAMI authentication.
The Blob linked service and saved proof/Friday image digests are unchanged.
The worker override is now pinned to build cj14 and `processInvoices` defaults to
false. Factory trust/security properties were preserved in the final preview.
[`Test-CapexAdfUami.ps1`](../../tools/Test-CapexAdfUami.ps1) records fresh
backups and validates/previews only; it does not deploy.

### Historical November 11 cj13 run: persistence verified, model stages blocked

- ADF RunId: `54208739-dea8-462b-9778-98ff7f0e876d`, **Succeeded** at
  `2026-11-11T14:29:49.8873952Z`.
- Exact worker execution: `capex-task-determination-proof-2sorcdy`,
  **Succeeded**. ACR cj13 digest:
  `3f9239c659b7f36372e8e7eba75a7b763ba26fe4bac1af101485ae30a8c26a11`.
- Four real source files, ten invoice packages, thirty lines, seven excluded
  ledger records. Two actual GPT extraction requests/responses.
- **Zero task/accounting/bundling model requests.** All ten packages were
  routed to non-model Review. SQL contains thirty Review task rows and thirty
  Review assessment rows, zero model bundle decisions/groups, ten review
  documents and one imported review handoff. These are exception records,
  not successful GPT task suggestions or CapEx/OpEx recommendations.
- Run-scoped `batch.json` stage is `REFERENCE_REVIEW_COMPLETED`, status
  `REVIEW_REQUIRED`. SHA256:
  `a3d5c9e5d6ad4ce6d434da9319594e4bb24700fecace6c5556b650dda8557066`.
- Read-only verifier execution `capex-task-determination-proof-wv07ksm`
  **Succeeded**, running
  [`validate_capex_adf_demo_run.sql`](../../sql/validation/validate_capex_adf_demo_run.sql).
  It returned `ADF_SQL_REVIEW_VERIFIED`: ten documents, thirty task/assessment
  lines, zero model bundle decisions and thirty non-model Review lines.
  Source document hashes reconciled. No analyst decisions exist for this run.

**Why the model decision stages did not run:**

| Source | Observed extraction/reference gate |
|---|---|
| Bruegmann | Extraction omitted invoiceDate; header adjustment evidence was incomplete. |
| Kimley-Horn | Extraction omitted invoiceDate and currency evidence; the service invoice has no quantity/unit-cost columns, and header adjustment evidence was incomplete. |
| Eight workbook invoice packages | No governed European TaskMaster/native DKK or EUR policy; no FX conversion is authorized. |

Both original PDF first pages visibly contain dates: Bruegmann August 26,
2026; Kimley-Horn July 31, 2026. **Do not describe the extraction omissions
as dates missing from the source.** No source facts, artifacts or SQL records
were patched to force an eligible result. No validation gate was weakened.
Before another paid full run, resolve PDF extraction quality and agree how
source-absent service quantities/adjustment evidence should affect eligibility.
The requested three-stage demo and browser analyst audit remain incomplete.

On the prepared private VM, the existing explicit CLI-user review mode can
open this imported run. From the extracted repository, use this single line:

```powershell
$env:CAPEX_SQL_SERVER='cict-ai-cus-sql.database.windows.net'; $env:CAPEX_SQL_DATABASE='cict-ai-cus-sqldb'; .\.venv-review\Scripts\python.exe -m autarch.capex.demo_v2_review --store azure-sql --sql-auth azure-cli serve --workflow-run-id 54208739-dea8-462b-9778-98ff7f0e876d --port 8765
```

Open the loopback review page on that VM. A real user still needs to inspect
the evidence and record an explicitly labeled demo action (for example Defer
with a reason); no action or browser verification is claimed here.

Earlier November 11 attempts are not this successful run: `405d2382-...`
failed initial SQL login timeout; `ca0fcdbe-...` passed SQL but exposed workbook
validator reuse. The validator was corrected and its Python 3.12 model
construction smoke test now runs during image build. The same-image SQL
diagnostic `capex-task-determination-proof-nlr4w2r` verified private DNS/TCP,
UAMI token acquisition and all 761 TaskMaster entries with no model calls or
SQL writes.

### Historical live preparation update: November 10, 20:07 UTC

- Corrected worker build `cj12` was published to the existing ADF pipeline.
  Digest: `81d581aac57c9552dadc66af70a8f0caccfb69a9fb3991e08467058d1f750d72`
  in `cictaicusacr.azurecr.io/capex/demo-v2-adf`.
- SQL preflight execution `capex-task-determination-proof-i3syk3y` succeeded
  using that image and the shared SQL connection helper: 761 TaskMaster entries,
  zero SQL writes and zero model calls. Direct SELECT/INSERT grants on the
  three review tables supplied access without review-role membership.
- Image-update preview showed only the existing pipeline modified. Publication
  succeeded; `processInvoices` still defaults to false. Both saved proof and
  Friday job image definitions were independently verified unchanged.
- Original-invoice ADF run `6baba80b-6cb7-469a-b0ab-b351f40987e8` started at
  `2026-11-10T20:03:54Z`. Discovery, all-source selection and saved-job safety
  gates succeeded. `StartJob` failed with `JobStartOverrideAuthorizationFailed`:
  Azure requires `Microsoft.App/jobs/write` for execution-template overrides.
  The inspected `Container Apps Jobs Operator` role does not include that action.
  No worker execution, model calls or batch SQL writes occurred for this run.
  This is not a completed rehearsal; output counts, SQL reconciliation and
  analyst audit remain unverified.
- The live pipeline was independently read back with 12 top-level activities
  and `lastPublishTime=2026-11-10T20:02:43Z`; the factory has no Git repository
  configured. Task suggestion, accounting and bundling execute inside the
  worker launched by `StartJob`, not as separate ADF activities.

### Historical platform-owner handoff: execution override permission

The approved temporary ADF system-identity exception needs a further explicit
authorization decision before another ADF run:

- Principal: `c631d874-9b97-4a98-9eac-eaf011d211e5`
  (`cict-ai-cus-capex-adf` system-assigned identity).
- Missing action: `Microsoft.App/jobs/write`, in addition to the existing
  job read/start/status actions.
- Requested maximum resource scope:
  `/subscriptions/0451df15-250e-42f5-b15c-f19a9bb9c21a/resourceGroups/cict-aisandbox-cus-rg/providers/Microsoft.App/jobs/capex-task-determination-proof`.
- Reason: Azure authorizes a per-execution image/command/arguments override
  against the job write action, even though the saved job definition is not
  changed by this pipeline.

This action also permits saved-job modification at that scope; it is broader
than start-only access. Have the platform owner approve and choose the narrowest
permitted role/assignment. Do not silently add Contributor at resource-group
scope, attach another identity, change saved jobs or create a role definition.
If the permission is declined, the current existing-only ADF design cannot
launch the override unchanged. A manual worker demonstration must be labeled
as manual, not as a successful ADF end-to-end run. Do not retry until effective
authorization has changed and propagated.

### Preparation while authorization is pending

- The local review CLI help check passed, and 21 focused review/document/audit
  tests passed on November 10. These are local/harness checks, not proof of a
  live analyst action against Azure SQL.
- Run the operator guide's
  [review-host prerequisite checks](thursday-architecture-demo.md#opt-in-original-pdf-extraction-and-sql-review-handoff)
  on the intended VM. Confirm the Python environment, ODBC driver, private SQL
  reachability and an already-assigned authorized identity before relying on
  the browser walkthrough. Alternatively, the explicit local-review
  `--sql-auth azure-cli` mode can use an already-authorized user's CLI sign-in
  without attaching an identity; grants to the worker do not authorize the user.
- Practice the opening, architecture explanation, real/demo disclosure and
  honest Review/zero-bundle explanations now. Leave the live evidence card
  incomplete until an actual batch and analyst audit have been verified.
- The approved UAMI route is now deployed and live-verified, as recorded above.
  Do not confuse that configuration success with completed model decision
  stages or an actual analyst review.

### Historical baseline before these live updates

At initial preparation on November 10:

- Actual ADF discovery of all four selected files had succeeded.
- The published `pl_capex_intake_check` still had only its `Dataset`
  Get Metadata activity, with no processing parameter.
- The initial read-only role query returned no job-scoped or inherited
  assignments for ADF's system identity. After Ehsan's response, a new check
  confirmed `Container Apps Jobs Operator` on `capex-task-determination-proof`
  for that identity as an explicitly temporary demo exception.
- Ehsan reaffirmed UAMI-based authentication as the agreed target. ADF is
  currently system-assigned only, with no UAMI attached or credential object.
  The worker already uses `cict-ai-cus-capex-id`. Do not describe the temporary
  ADF system-identity grant as completion of the UAMI design.
- The proof job's saved image, shared identity, manual/single-replica settings,
  zero retries and 900-second timeout were unchanged.
- The expanded worker/review path passed local tests, including actual PDF
  rendering. The new path's model responses were mocked, and SQL transaction
  tests used a DB-API harness, not a live SQL Server.
- No new worker image build, ADF publication or full live execution was performed
  during this preparation.

**Use the live sequence below only after the readiness gate passes.**
Otherwise use the explicitly labeled fallback near the end. Local tests and a
green file-discovery activity do not prove the new cloud path works.

## 1. Before the meeting: readiness gate and tabs

### Go/no-go checklist

- [x] ADF has effective authorization for execution overrides at proof-job
      scope, including the separately approved `Microsoft.App/jobs/write`
      action. Jobs Operator alone was proven insufficient by the live run.
- [x] State the identity mode accurately: the three ARM Web activities use
      approved `cred_capex_uami`; the existing Blob linked service retains
      its system-identity connection.
- [x] The worker identity's batch SQL effective permissions are verified.
      Migration 014 already exists; do not ask for new tables by default.
      The corrected-image preflight passed the required permissions and real
      TaskMaster comparison. Analyst decision writes still need live validation.
- [x] The image has been built in the existing registry and its immutable
      digest recorded. The image build's ODBC/PDF/CLI smoke checks passed.
- [x] The separately approved ADF update was published to the existing pipeline
      and dataset, without new services or changes to saved job definitions.
- [x] An actual exception-routing/persistence rehearsal passed within 900 seconds.
- [x] Its named job execution succeeded, its run-scoped `batch.json` exists,
      and SQL/review results reconcile for the **same ADF RunId**.
- [x] An eligible original-source batch actually exercises GPT task,
      CapEx/OpEx and bundling stages: cj14 RunId in the current evidence card.
- [ ] The existing private SQL presentation client is open and ready.
      Do not depend on signing in, installing drivers or changing networking
      during the presentation.
- [x] The actual results are known: extracted lines, task/accounting outcomes,
      exceptions, bundle decisions/groups and model attempts. Do not copy
      counts from mock tests or Friday's run.
- [ ] Any supplemental synthetic example is visibly labeled and kept separate.
- [ ] The opening and recommendation screens distinguish real invoices and
      TaskMaster from dummy/demo business assumptions and demo/test outputs.

### Open these tabs in advance

1. Storage account `cictaicusst`: container `landing`, folder `capex/input`.
2. ADF Studio for `cict-ai-cus-capex-adf`: Author and Monitor views of
   `pl_capex_intake_check`.
3. Container Apps Job `capex-task-determination-proof`: execution history/logs.
4. Storage output for `landing/capex/output/adf-runs/<ADF-RunId>/`.
5. The existing private SQL connection to
   `cict-ai-cus-sql.database.windows.net`, database `cict-ai-cus-sqldb`.
6. The current evidence card and read-only presenter SQL query. Power Apps
   review is future work; no review-browser demonstration is required.
7. The frozen Friday fallback, clearly labeled as historical evidence.

Prepare this small evidence card from the **completed live rehearsal**:

| Field | Fill from the actual run |
|---|---|
| ADF RunId / workflowRunId | `4156fe29-9f0a-42cb-8cb3-ce96cf82f6bb` |
| Named job execution | `capex-task-determination-proof-q4l3jjl` |
| Worker image digest | cj14, `e843176c81a289f68322fb64ab9c210ec76241f604747f6a12b0bcaaaa6f7e7a` |
| Output folder | `landing/capex/output/adf-runs/4156fe29-9f0a-42cb-8cb3-ce96cf82f6bb/` |
| SQL verification | `ADF_SQL_REVIEW_VERIFIED` for that RunId |
| Source / package / actual line counts | 4 / 10 / 29; seven excluded ledger rows |
| CapEx / OpEx / Review and bundle groups | 0 / 0 / 29; eleven NO_BUNDLE decisions, zero groups |
| Review run and audit | Same RunId imported; Power Apps/analyst audit deferred |

The same RunId must connect the screens. Never select "latest execution" as a
substitute for the execution returned by this ADF run.

## 2. Opening: explain the whole flow (0:00-1:00)

**Show:** ADF pipeline overview, or the flow below.

```text
Existing Blob input folder
  -> ADF discovers and checks the four selected source files
  -> ADF starts the existing proof job with a one-execution worker override
  -> Worker verifies SQL access and the actual SQL TaskMaster catalog
  -> Worker extracts original PDFs / normalizes workbook invoice rows
  -> Code validates source facts and routes unsupported inputs to Review
  -> Eligible invoices receive model task, accounting and bundling recommendations
  -> Native SQL results, model evidence and analyst-review handoff commit together
  -> Worker publishes batch.json last; ADF checks the named execution and marker
  -> Analyst opens persisted source evidence/results and records a review action
```

**Say:**

> We start with the actual invoice files in the existing storage account.
> Data Factory coordinates the batch; the worker performs extraction and
> validation, asks the model for recommendations, and saves the results.
> Task suggestions use the published SQL TaskMaster. Accounting and bundling
> are recommendations, not business approvals. The analyst receives the
> original source evidence and the recommendations. Authenticated analyst
> decisions and audit through Power Apps are a later phase.

> Only the invoices and source TaskMaster are real business inputs here.
> All other supplied business data is dummy/demo data. These are demo
> recommendations, not approved Circle K accounting policy or transactions.

> We are reusing existing Azure resources. We are not creating a new service,
> updating ERP, or allowing the model to write SQL directly.

**If identity comes up, say:**

> ADF's ARM calls and the worker use the approved user-assigned managed
> identity. The existing Blob linked service still uses ADF's retained system
> identity. The UAMI conversion is deployed and verified.

**Architecture clarification:** this demo uses one batch worker and in-process
model calls. It does not claim that separate agent/reference/review APIs or a
Power App have been deployed.

## 3. Show all the sources, not just Bruegmann (1:00-3:00)

**Where:** `cictaicusst` -> `landing` -> `capex` -> `input`.

**Point to all four files:**

- `Bruegmann  - INV1262027.pdf-135d03ac-3598-498a-83fe-d273d046bfea.zip`
- `Kimley Hor - 36764068GRP005.pdf-58aceec5-f35a-48a7-8faa-2f1a195af203.zip`
- `JC2000A07465-Ariba.xlsx`
- `JC2000A07814 - Ariba+Proj.tool.xlsx`

**Say:**

> Bruegmann is only one of the inputs. We also have Kimley-Horn and both
> JC workbooks. A file is not necessarily one invoice: the selected invoice
> rows in the workbooks produce seven DKK invoice packages and one EUR
> package. Together with the two PDF invoices, that is ten packages.

> Seven other ledger rows are kept as exclusion evidence, not silently
> counted as invoices. The earlier normalization had thirty lines, but fresh
> PDF extraction can produce different line counts. We show the actual
> count for this run rather than force it to match an older result.

**Evidence:** later show the same four source URIs/hashes in `intake.json`.
Do not claim that unrelated container folders were processed.

## 4. Show ADF starting and tracking the batch (3:00-5:00)

**Where:** ADF Studio, existing `pl_capex_intake_check`.

**Show these activity groups after the approved update:**

1. `DiscoverEuropeSources`, `DiscoverNorthAmericaSources`,
   `RequireProcessingOptIn`, `SelectEuropeFiles`, `SelectNorthAmericaFiles`,
   `RequireInvoiceSources`.
2. `ReadExistingJob`, `RequireSafeJobConfiguration`, `StartJob`,
   `RequireExecutionIdentity`.
3. `WaitForExecution`, `RequireExecutionSucceeded`,
   `CheckCompletionMarker`, `RequireCompletionMarker`.

**Say:**

> ADF discovers both regional input folders and checks that files are present.
> The worker independently enumerates those same folders; ADF is not copying
> PDFs through a Copy activity or sending invoice content to ARM.

> Processing is deliberately opt-in. The pipeline's default is discovery
> followed by an explicit safety stop. For an approved processing run,
> `processInvoices` must be true.

> We supply True as a per-run parameter through Trigger now or the createRun
> API. The saved default stays False. If the parameter is omitted or False,
> RequireProcessingOptIn stops the run before worker/model processing.

**If a fresh run was approved:** use **Add trigger -> Trigger now**, set
`processInvoices=true`, and record its RunId. Starting processing incurs cost.
Do not trigger just to make the screen look active.

**Otherwise:** open the completed rehearsal in Monitor and clearly call it a
replay of that actual execution.

**Say:**

> This starts the existing `capex-task-determination-proof` job with a pinned
> worker image for this execution only. The saved proof-job configuration
> and Friday's job are left alone. ADF follows the execution returned by
> this start request, not whichever execution happens to be newest.

**Proof:** show `StartJob`'s execution name/ID and that exact execution's
status/logs. The saved job Overview image is not evidence of the override
image; use the ADF start body and recorded execution/build evidence.

Do not say that the separate preparation/dispatch jobs or a Service Bus flow
were triggered. That is not this pipeline's implementation.

## 5. Show extraction and validation (5:00-7:00)

**Where:** this run's output folder; `intake.json`, an `extraction` audit
record, the corresponding `processing-packages` record and
`reference-exceptions.json`.

**Say:**

> The worker checks SQL access and verifies the actual published TaskMaster
> against the pinned catalog before inference. A catalog change or missing
> permission is a technical stop, not an invitation to guess.

> For the two ZIP sources, it opens the original PDF member, renders it,
> asks the model to extract structured facts, and validates the response.
> The audit links the archive hash, PDF hash, pages, prompt and response.
> The workbooks use their invoice-row normalization; we do not pretend
> they went through PDF vision extraction.

> Missing or inconsistent evidence stays visible. This demo explicitly
> permits provisional recommendations for reliable line evidence with
> incomplete noncritical details. The warnings and nulls are retained.
> Hard failures still route to non-model Review; we do not silently substitute
> preprocessed facts and claim fresh extraction succeeded.

**Show:** one original PDF alongside its extraction and one workbook invoice
package. Point to validation/review reasons rather than hiding them.

## 6. Show task suggestions and CapEx/OpEx recommendations (7:00-10:00)

**Where:** the existing private SQL client or persisted review result.

| Stage | Source / persisted evidence |
|---|---|
| Governed task catalog | `pub.v1_TaskMaster` |
| Per-line task suggestions | `task.TaskSuggestion` |
| Accounting recommendation and review reasons | `capex.Assessment` |
| Assessment run counts | `capex.AssessmentRun` |
| Model prompts/responses/provenance | `capex.LlmShowcaseRun` and run artifacts |

**Say:**

> The model proposes a task from the supplied active catalog. Code checks
> the response and persists the suggestion. TaskMaster is a task/category
> catalog, not an inventory of physical assets at each store.

> The accounting step then proposes CapEx, OpEx or Review, with rationale,
> cited demo policy settings and missing inputs. Code validates the contract,
> policy consistency and arithmetic. It does not turn a model answer into
> an approved accounting decision.

> The supplied USD policy assumptions are unapproved demo settings. We do
> not apply the USD threshold to DKK/EUR or invent an exchange rate. The
> eight JC packages lack the governed regional/native-currency references
> needed for this path, so their lines receive explicit, non-model Review
> tasks and assessments.

> The TaskMaster catalog is real; the policy and any supplemental context
> are dummy/demo inputs. A task suggestion or accounting row is a demo
> output, even though its SQL persistence and provenance are genuine.

**Point out:** the assessment's `TaskSuggestionID` links back to the exact
task row, and `WorkflowRunId`, package, invoice and line identify the source.
Non-model exceptions have `UsedLlm=0` and task model metadata
`NOT_CALLED_REFERENCE_REVIEW`; do not attribute them to GPT.

If the actual new run has only Review results, say so. Do not borrow CapEx/OpEx
counts from Friday and label them as the new run.

## 7. Show bundling honestly, including a zero-group result (10:00-12:00)

**Where:** per-line bundle decisions/reasons and any proposed groups.

| Surface | Meaning |
|---|---|
| `capex.BundleDecision` | Model-backed per-line `BUNDLE`, `NO_BUNDLE` or `REVIEW` |
| `capex.BundleCandidateGroup` / `capex.BundleCandidateMember` | Actual proposed groups/members |
| Non-model `capex.Assessment.BundlingDisposition` | Explicit Review disposition for routed exceptions |

**Say:**

> Bundling asks whether supported lines represent one asset, not merely
> whether several lines share a task code. Code gates eligible members and
> checks identity, currency, membership and sums.

> The real inputs do not supply governed Site/Project context for this
> handoff. That absence is preserved. We do not invent store/project IDs
> to force a positive bundle. Zero proposed groups can be the correct,
> reviewable result.

**Show the actual outcome.** A model bundle decision is not a group, and a
provisional group is not an approved asset. Routed non-model exceptions do
not go into the GPT-only bundle-decision table.

**Optional, only as a separate labeled exhibit:** use the previously verified
synthetic positive control to illustrate two USD 600 components proposed as
one USD 1,200 assembly. Say: "This is synthetic test evidence of the positive
proposal path, not a bundle found in these source invoices." Keep its RunId,
policy context and counts separate. Do not run a new control without approval.

## 8. Prove persistence, not just a successful start (12:00-14:00)

**Where:** ADF Monitor, named job execution, run-scoped output and SQL.

**Say:**

> A successful ARM start is not our completion signal. The named job must
> finish successfully. Native recommendation rows, model evidence and the
> analyst handoff are committed in one application-owned SQL transaction,
> with linked-row count readback. A failure rolls that transaction back.

> The worker writes `batch.json` last. ADF checks its existence after the
> execution succeeds. Its Binary dataset does not parse the JSON; we inspect
> its content and the SQL verification separately.

**Show in `batch.json`:** matching `workflowRunId`, actual counts,
`freshPdfExtraction=true`, `taskMasterSource=pub.v1_TaskMaster`,
`sqlPersistence`, `reviewStatus=AWAITING_ANALYST`, and `erpWrites=0`.

Run the read-only [ADF SQL verification query](../../sql/validation/validate_capex_adf_demo_run.sql),
with `@WorkflowRunId` set to this completed ADF RunId, through the authorized
private SQL connection. Show `ADF_SQL_REVIEW_VERIFIED` and the per-invoice
summary. Both the verifier and presenter query have been run successfully
against the current completed run from the authorized private workload.

`review.json` and candidate result counts alone do not prove a SQL commit.
If the job or final marker fails, stop and inspect; do not silently rerun an
uncertain start. A fresh approved retry uses a fresh RunId.

## 9. Future phase: Power Apps analyst review, not part of this demo

**End the current live walkthrough at SQL.** Explain that Power Apps will
provide the authenticated analyst experience later. Do not claim that it
already exists or that an analyst audit is required to complete today's
ADF-to-recommendation-to-SQL scope.

The loopback prototype instructions below are an optional historical/operator
appendix, not a required presentation step and not a Power App.

**Where:** the already-open loopback review page for the same RunId.

The [operator guide](thursday-architecture-demo.md#opt-in-original-pdf-extraction-and-sql-review-handoff)
contains the `--store azure-sql serve` command. It needs existing private
connectivity and an identity already assigned to that compute with SQL
permissions, or explicit `--sql-auth azure-cli` with the signed-in user's
existing SQL permissions. The review VM has been confirmed to have no managed
identity; its Python dependencies, Driver 18 and SQL TCP connectivity passed,
and its explicit Azure CLI SQL preflight passed on November 10: SELECT on
`mvp_review.imports`, `documents` and `decisions`, plus INSERT on `decisions`.
The VM can use the existing signed-in account without an identity attachment.
An actual same-run browser review and saved audit remain unverified. Do not open public
networking, attach identities or provision a host to bypass this requirement.

**Show:** original source, extraction/normalization, task, accounting,
bundling disposition, missing inputs and review history.

**Say:**

> This page reads the committed handoff and source evidence from the existing
> `mvp_review` tables, not a manually retyped result. PDF sources can be
> previewed; workbook sources can be downloaded.

> This is a loopback demo prototype, not a deployed Power App or browser-SSO
> experience. The analyst label entered here is not an authenticated user
> identity. The separate authenticated API is not claimed to be deployed.

**Safe rehearsal action, only on the approved demo run:**

1. Select an invoice with unresolved inputs.
2. Enter analyst label `Demo analyst`.
3. Enter reason `Demonstration only: defer pending source/context review`.
4. Click **Defer**.
5. Refresh, then show the saved version, timestamp and hash-linked audit.
6. Optionally show the corresponding `mvp_review.decisions` row.

**Say:**

> The review action is durable, but it does not overwrite the original
> recommendation, recompute accounting, train the model, or post to ERP.
> A correction marks an item for reprocessing. Unresolved items cannot be
> confirmed as though their missing evidence was supplied.

Avoid the simulated POPA confirmation checkbox in the main walkthrough.
If asked, explain that it is a simulation with no POPA integration.

## 10. Closing (17:00-18:00)

**After a verified live run, say:**

> We traced the real files through ADF orchestration, extraction and
> validation, governed task suggestions, accounting and bundling
> recommendations, linked SQL results, and analyst review.
> We also preserved the exceptions instead of manufacturing missing facts.
> The result is a reviewable recommendation, not automatic capitalization
> approval or ERP posting.

> To reiterate: the invoices and source TaskMaster are real; the other
> business inputs and resulting decisions shown here are demo/test data.

> The next production steps include governed regional policy/context,
> resolved extraction eligibility, an authenticated analyst experience,
> and approved downstream integration. Those are not being presented as
> completed capabilities today.

## If the new live path is not ready

**Say this first:**

> The new ADF run completed and its SQL exception records and review handoff
> reconcile. All sources required Review, so it did not exercise GPT task,
> accounting or bundling decisions. Analyst audit is also unverified. I will
> show those limits and keep historical model evidence separate.

1. Show actual ADF file-discovery output for all four sources.
2. Show the completed exception-routing run and explain which model stages
   were not reached. Explain the intended eligible-input flow using section 2.
3. Show the frozen Friday cloud evidence:
   - Job `capex-demo-v2-sql`, execution `capex-demo-v2-sql-qfr1i2b`.
   - Workflow `friday-sql-gpt-contract-v4-20261105T150000Z`.
   - The saved job uses `--allow-synthetic-inputs` and fixture
     `FRIDAY-DEMO-2026-11-06-V1`. Label its staged snapshot as a demo
     fixture, not evidence of fresh extraction of the original invoices.
   - Ten staged packages, thirty lines, thirty task suggestions, thirty
     accounting assessments and thirty model bundle decisions.
   - Twenty-two model requests/responses; 7 CapEx, 2 OpEx, 21 Review;
     zero proposed groups.
4. State explicitly: those are **Friday's saved results**, not a new
   ADF-triggered execution, fresh extraction or completed new review handoff.
5. If useful, show a labeled local/synthetic review example separately.
   Do not relabel a SQLite example as Azure SQL.

For a live batch still running, use the completed rehearsal evidence card
and say which RunId is completed versus in progress. Never mix their outputs.
Do not fill an on-stage wait by changing permissions, networking, resources
or the job timeout.

## Quick answers

| Question | Answer |
|---|---|
| Which data is real? | The original invoices and source SQL TaskMaster. Other supplied business inputs are dummy/demo data; recommendations and analyst decisions are demo/test outputs. Execution and audit evidence is genuine. |
| Why four files rather than three invoices? | Two PDF archives plus two workbooks; the selected workbook rows represent multiple invoices. |
| Does ADF perform the AI extraction? | No. ADF orchestrates; the batch worker invokes the model and validates outputs. |
| Is ingestion event-triggered? | Not in this increment. The pipeline is manual and processing is explicitly opt-in. |
| Does the model query or write SQL itself? | No. Application code supplies governed references and owns SQL operations. |
| Is ADF already using the UAMI? | Yes, for all three ARM Web activities. The existing Blob connection retains ADF's system identity. |
| Why are some lines Review? | Missing source/context or governed regional/currency policy is preserved, not guessed. |
| Are positive bundles guaranteed? | No. Show actual decisions; zero groups is valid. Synthetic positive controls stay separate. |
| Is TaskMaster a physical asset register? | No. No existing physical asset ID or historical asset match is invented. |
| Is cross-run/history-based bundling shown? | No. This flow evaluates the current batch, not a persisted physical-asset history. |
| Has a Power App or ERP integration been delivered? | No. This is a demo review prototype with no ERP writes. |
| Does green ADF discovery mean processing finished? | No. Require the exact execution, final marker, SQL readback and matching review run. |
