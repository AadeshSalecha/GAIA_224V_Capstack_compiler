# Human review and poster verification — 2026-11-26

## Data and blinding

The frozen source is `archive/cs224v` commit `e45a6969e3e10813f70de370c24af070f35fe1c4`. Preparation reads only allowlisted original case-study runs, common briefs and exported grounding tasks. It does not read grading keys, existing answers or grade CSVs, and does not query a live database or search the web.

The packet has 66 unique rationales plus six exact hidden-repeat displays, three methods, seven briefs and 11 slots. Every selected rationale maps uniquely to its archived writer evidence; all 72 displays have evidence. The common full brief supports usefulness review; source support is assessed against the separately identified archived writer context and evidence. No substantive source wording was rewritten. Automated contact/credential scans found no contact fields, emails, phone candidates or credential labels.

Study ID: `human-rationale-224v-v1`; protocol: `1.0`; source hash: `70f846dd867c33f9f002bd3bb3be430876121392455f5d35e20c8a2cbb0c129a`.

Private R2 uploads were integrity-checked before upload. The existing bucket has no public development URL or custom domain. The reviewer packet, server-only manifest and protocol were uploaded under `human-review/v1/`; no real rating state was created by setup or QA.

## Local verification

- Existing Python suite: **95 passed, one skipped**. The unchanged skipped test requires an explicitly configured isolated analyst scratch database; this review feature uses neither matching nor a database.
- Audit preparation/analysis: **four tests passed**, covering complete/locked guards, paired brief aggregation, repeated-item exclusion, assessable denominators, source identity and paired bootstrap.
- Review API: **14 tests passed**, including masked exports, fixed routes, unavailable data, partial autosave, input limits, rubric consistency, evidence order, changed snapshots, concurrent R2 conditional writes, incomplete finalization, immutable lock, private mapping checks and unavailable-mapping rollback before locking.
- Existing Worker integration checks plus the two new authorization/origin cases: **13 passed**. All review UI/API/export routes reject unauthorized requests before touching storage; cross-origin mutations fail first.
- Existing JWT authentication checks: **11 passed**.
- Full combined Node edge/auth suite: **118 passed**, including the review checks above.
- Review JavaScript syntax and Worker build passed.

**57 synthetic browser checks passed** at phone (390px), tablet (820px) and desktop (1440px) sizes, including stage-jump controls that avoid mobile scroll-back. There were zero JavaScript errors or external requests. These tests use only loopback fixtures and synthetic ratings. They cover desktop/mobile source gates, text-only rendering of untrusted rationale/evidence, partial save and refresh, navigation waiting for saves, interrupted save/retry, conflict protection, backup downloads, explicit browser-draft restore, service outage, failed finalization without reveal, successful finalization and immutable results. They do not invoke production APIs, models or databases. Metadata and screenshots are under `/workspace/artifacts/human-review-qa/`.

The actual masked 1.34 MB packet was also loaded in an isolated local browser at desktop/mobile sizes, with all ratings unset and GET-only synthetic transport. Its 72 items and exact rationale DOM content passed overflow/error checks; no source-body screenshots or logs were produced. This verifies rendering, not a human judgment.

## Poster

The editable one-slide poster is 36×24 inches, with 417 visible words and 344 native shapes. PowerPoint output was rendered to PDF/PNG and visually inspected. Shape bounds, plot values and QR destination were checked. The plotted results use only the supplied report’s frozen statistics; the 34% result names its 52/151 denominator, and grounding names its claim-level unit and 88 rationales per method. The newer reranking prototype is not represented as benchmarked.

Both human panels are empty and visibly labeled pending. No actual human results or synthetic observations are presented as study findings. The supplied report DOCX is unchanged.

## Hosted release

The review is deployed at <https://gaia-capital-stack.pages.dev/review>, with 100% traffic on Worker version `4cd57b97-822a-476c-a272-b4b6b1c836c7` (2026-11-26 16:49 UTC), deployment event `cc3c2d6d-fc09-4396-9ff0-68f1c4f1cb0b`. The existing compute image/instance, resources, secrets, authentication and public demo were preserved. Workers.dev/previews remain disabled; the R2 bucket remains private. The three frozen objects and their sizes/hashes were checked, with no real rating state present at post-release inspection. See `release.json` for immutable identifiers and hashes.

A current normal-user login and first save require the actual reviewer; no recording identity, token, public preview exception or authentication bypass is introduced for QA. No model/database workflow is claimed from these review-only checks.

Post-release unsigned CURL checks returned Access redirects (302) for the review HTML, JavaScript, CSS, API, exports, results, finalize path and guessed private-data path. The independent public demo still returned HTTP 200. These verify the external login boundary; authenticated first use/save remains the reviewer’s step. The shell HTTP check uses the inherited proxy and TLS verification.
