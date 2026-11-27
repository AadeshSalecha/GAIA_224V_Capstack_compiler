# Three-way preference review and poster verification — 2026-11-27

## Active study

The active study is `human-rationale-preference-v3`, protocol `3.0`: 23 matched comparisons, 69 unchanged original rationales, seven briefs and nine financing slots. Each comparison fixes the canonical provider, opportunity and slot across the three methods' original top-eight recommendations. Opaque IDs, comparison order and A/B/C positions use separate seeded streams and remain fixed on refresh. Public items contain only the shared context and three original rationale texts; the method mapping and original ranks are server-only.

Source/study hash: `4ff45bfbb04c9573369837d118015f3afa4236c7e777ec302a993d74b31a932e`. Exact source text, provider identity, slot alignment and legacy definition preservation were checked. Automated scans found no email, international-phone or credential-label patterns in the public packet. No new rationale generation, model call, database query or prior machine-grade lookup was used to prepare it.

The author records a complete order using best/least choices, explicit ties, or an explicit skip. Optional notes and a separate none-useful flag remain independent of relative preference. The first tap is saved as auxiliary selection metadata with null ranking and does not count as a vote. No preference is inferred from old usefulness or source-support grades. All 23 decisions must be complete or explicitly skipped before locking and method reveal.

Metrics split first-choice credit among ties and average occupied rank positions. Provider comparisons are averaged within slots, slots within briefs, and covered briefs equally. Skips are excluded with coverage shown; all-skipped metrics are null. None useful is reported separately and does not erase a relative ranking. This is a single-author preference study among shared recommendations, with prior familiarity, intersection selection and different original writer contexts. It does not establish factual accuracy, grounding, inter-rater agreement or full ranking quality. No confidence intervals or significance claims are produced.

## Preserved source reviews and capture limits

All six v1/v2 frozen definition files remain byte-identical. Native post-release metadata confirmed all eight old R2 objects, including saved human answers, retain their pre-release ETags. The fixed protected archive export routes return those prior answers without method mappings or source items. Old browser drafts keep their original study keys, and stale v1/v2 mutation payloads cannot write v3 state.

The earlier grounding packets remain historical reconstructions with documented shared-context, truncation and possible post-hoc/circular-support limitations. Existing packets and scores were not silently changed or recomputed. Preference v3 displays original rationales directly and does not use those source packets as factual verification. [Capture limits and future correction](../ROADMAP.md#matching-quality).

## Verification

- Combined edge/auth Node suite: **125 passed**, including 21 preference API checks. Coverage includes valid orders/ties/skips, independent none-useful flags, bounds, saved first selections, source/protocol guards, R2 concurrency, complete locking, unavailable mappings, private method reveal and fixed read-only legacy exports. Unauthorized archive routes are rejected before storage is read.
- Python audit preparation/analysis: **15 passed**, retaining v1/v2 compatibility and checking exact matched texts, identities, deterministic preparation, tie scores, skip coverage, weighting and complete/locked export guards. Synthetic figure rendering was inspected and temporary figures removed.
- Existing Python compiler/analyst suite: **95 passed, one skipped**. The unchanged skipped integration requires an explicitly configured isolated analyst scratch database; preference review performs no matching or database operations.
- Four wholly synthetic cross-language scenarios (strict order, all ties, all skips and mixed ties/skips/none useful) matched backend and Python method/brief/slot metrics and coverage within `1e-12`.
- The actual frozen reviewer/manifest pair passed a pure structural check with an in-memory all-skipped fixture: 23 comparisons, three methods, seven briefs and nine slots; null preference metrics and zero ranked coverage. No API, storage or actual rating state was used or written.
- **91 synthetic browser checks passed**: 66 flow checks, 20 layout checks and five independent-none-flag checks. All six strict orders, six two-way ties, all ties, skips, first-tap server/fresh-browser resume, drafts, failed saves, conflicts, exports, all-23 locking, no pre-lock reveal, all-skipped N/A and seven brief markers per method were checked. Phone/tablet/desktop layouts preserve all three texts, keyboard/touch operation and escaped untrusted content. Zero JavaScript errors or external requests occurred.
- Actual public packet rendering was checked read-only at 390/820/1440px: 71,086 bytes, 23 comparisons, three original options each, exact text and fixed A/B/C positions after refresh. All local fixture ratings remained unset; no rationale screenshots, source logs or private method mapping were accessed by browser QA.
- JavaScript syntax and Worker build passed. Final UI hashes match the browser QA record; deployed Worker SHA256 is `8abca96b8e98f55a221ddd3d9445aa2cd9da8980e6aebe1574491f32c6773c52`.

QA artifacts are under `/workspace/artifacts/human-preference-qa/`. Fixtures and structural checks are not human outcomes. No actual preference votes or human-result figures were created by implementation or QA.

## Hosted release

The review is deployed at <https://gaia-capital-stack.pages.dev/review>, with 100% traffic on Worker version `28e4d78a-7402-4b65-b8d8-086a68e24044` (2026-11-27 13:49 UTC), deployment event `714ac65a-357d-4535-821b-b611fb66e5f7`. `release.json` records the exact build and object hashes.

Active definitions use private R2 `human-review/v3/`; no v3 state object existed at post-release inspection. V1/V2 prefixes are retained. Compute image/instance, knowledge/matching behavior, runtime resources, secret bindings and Access policies are unchanged. Workers.dev/previews stay disabled; R2 has no public URL or custom domain. Eight unsigned UI/API/export requests returned Access redirects (302); the independent public demo returned 200. These are deployment/configuration/gate checks, not an independent authenticated first preference-save test. No authentication bypass or temporary recording identity was introduced.

## Poster

Editable 36×24 PowerPoint, print PDF and preview were regenerated and visually inspected: 422 visible words, 344 native editable shapes, zero picture objects and no shape-bounds issues. Both human preference panels remain empty and visibly pending. They name 23 matched comparisons/69 original rationales, seven briefs/nine slots, author preference and its limits. The separate benchmark remains seven briefs/11 slots, and all reported quantitative chart values are unchanged. GPT grounding is explicitly labeled as reported support against reconstructed archives. The supplied report remains unchanged.
