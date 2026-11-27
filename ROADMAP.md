# Roadmap

Known gaps, left out on purpose so far. Each is work on a scale of weeks to months. What is being done now is in [docs/status.md](docs/status.md).

## Data coverage

- **Global DFI and catalytic layer.** About 1,100 global rows were out of scope for the TARA work that built GAIA: no sector scores, almost no text, and 452 still uncategorised (`REVIEW`). The rows are imported so the names are not lost, but apart from those with existing evidence, the 12 DFIs in the deal file and the interviewed institutions, they carry only category defaults until enriched.
- **East Africa.** Kenya, Tanzania, Uganda and Rwanda have no dossiers and no interviews. Their only recorded deals are public DFI disclosures (loaded from the full DFI dashboard download), and the held-out test and case studies use Asian deals.
- **Long tail.** About 7,380 rural banks, co-ops, SACCOs, MFIs, money lenders and digital lenders with no evidence and no signal are not imported. They remain in the `GAIA_TARA` repository and in the Supabase backup.
- **Even enrichment.** Web research now covers 677 institutions: DFIs, development banks and guarantors, then the investors in the evaluation and the thinly documented focus providers. 294 focus providers with two or three evidenced fields are not researched (the tail of `data/private/coverage/enrich_ids.txt`), and the long tail outside the focus cohort has never been read (`eval/coverage.py` measures the spread).
- **Mandate terms beyond the focus cohort.** Ticket size, tenor, currency and exclusions are effectively empty in GAIA. The method on branch `claude/charming-pasteur-yr9qor` of `GAIA_TARA` (fact schema, quality gates, vendor prompts) is the starting point; its own report says the vendor run failed its fill gate, so it needs rework before scaling.
- **Interviewed institutions missing from GAIA.** Monetary Authority of Singapore / FAST-P has no row (Green Guarantee Company was added as a new provider). Standard Chartered has only local subsidiary rows; FMO, GCF and PIDG exist only as country-tagged rows with no global parent.
- **Remaining interviews.** About 25 targets in the tracker were never interviewed.
- **Convergence historical deals database.** GAIA_TARA holds only Convergence's investor list (2,512 investors, no geography and no deals; 211 were inserted into GAIA, 1,982 parked in `data/broader_gaia/convergence_global_investors.csv`). The owner is obtaining Convergence's database of blended-finance transactions. Load it like the DFI file: one `gaia.deal_history` row per investor and deal (role, instrument, amount, country, year), resolving investor names through `gaia.provider_alias`, and add the parked investors that appear in it as providers. It would give blended-finance deal history to the funds, foundations and catalytic investors that now have none.
- **More DFI deals.** The full DFI dashboard download (15,792 deals, 14 DFIs) is in `data/snapshot/2026-11-12/extra/`. Loaded: the seven markets, East Africa and the rest of South, South-East and East Asia, single-country deals only. Not loaded: 825 multi-country deals (regional funds and facilities), the other regions, and IDB Invest and FinDev Canada, which have no provider row.
- **Central-bank balance sheets** as a source for assets under management.

- **Names GAIA may lack.** The rest of the unlinked `cefr_role_tags` pool (about 5,200 rows, mostly low-signal originators) is not imported; 6 names in `source_records` that GAIA may have lost were resolved (one kept as a thin provider, three as aliases, two left out; `data/curation/orphan_resolution.csv`); 22 `REVIEW` rows could not be identified even with a web check.

## Data quality

- **Per-field dates and confidence in GAIA itself.** Only sector tags and their evidence quotes carry them. Core institution fields have neither.
- **Dossier transactions.** Amounts, currencies and instruments are free text; many cells say "not verified".
- **Low-confidence duplicate groups** left unmerged (see `data/curation/README.md`).
- **Sync back.** Supabase serves `gaia` and `kb` since the 2026-11-18 cut-over ([docs/07_sync_back.md](docs/07_sync_back.md)); a re-sync script for later pushes is still to write.

## Matching quality

- **Grounding input capture and provider-specific evidence.** Archive the actual messages and bounded tool responses seen during generation, including SQL query definitions, row identifiers, ordering and explicit truncation metadata. Historical exports can concatenate a shared research log, cut it at 20,000 characters, reconstruct records after generation or retain more context than the writer saw. One offline capture path also appends generated final reasons; those conclusions must never serve as independent evidence. Present each provider's relevant source records with optional research context, retaining a complete, versioned transcript. Validate archive-to-input correspondence and re-evaluate affected grounding comparisons in a separate version; keep existing packets and grades unchanged. Until then, interpret support against archived material rather than assuming exact writer-input faithfulness or primary-source verification.
- **No expert evaluation.** An automated evaluation exists ([docs/evaluation.md](docs/evaluation.md)); the field weights are untuned and nothing is checked against expert shortlists or a human preference test.
- **No validated restrictions.** An agent's audit found 16 of 60 solver-checkable restrictions right, 21 wrong (now quarantined) and 19 partly right. Until a person validates the right ones and corrects the partly-right ones (`scripts/review_restrictions.py`), the solver can only return eligible or inconclusive.
- **Scope of a limit.** Most wrong restrictions are one product's or programme's terms read as the institution's. The clause model records which instrument a limit applies to, not which product, window or programme; extraction should ask, and the model should store it.
- **Ranking for investors with little deal history.** With corrected deal data the pipeline ranks ahead of a country deal-count lookup and the LLM baselines on held-out deals, but for investors with one to three recorded deals it reaches the top 10 one time in ten. The ranking rewards documentation volume; capping evidence credit per field is one option.
- **Free-text exclusions** (170) are shown to the analyst but not checked by the solver. Turning the common ones (coal, fossil fuels, minimum rating) into vocabulary terms would let the solver use them.
- **Ticket size is the weakest field**: 19 providers have a deal-derived range, about 110 a GAIA check size, a handful an interview figure. Most verdicts assume the ticket fits.
- **Partial participation.** A provider whose maximum ticket is below the slot size is treated as not fitting; in practice it could take part of a syndicated slot.
- **Slots.** The brief's slots map to one instrument each; two tranches of the same instrument in one deal are not distinguished.

## Product

- **Provider-evidence provenance and transaction drill-down.** Distinguish verbatim document excerpts, computed deal-history summaries and category assumptions in the analyst view. Generated text such as "4 recorded deals" must be labeled as a computed summary rather than a source quotation. Preserve the contributing deal IDs, snapshot/version, aggregation filters and calculation method for each derived clause; let analysts open those exact transactions, their dates/instruments/amounts, and original source links or passages where retained. Show missing provenance explicitly. Country, instrument and ranking-bonus counts can use different transaction sets and must not be presented as one jointly verified set.
- **Inspectable inputs for assumptions.** When an assumption mentions a recorded ticket range or another non-matching observation, attach the originating clause ID, numeric bounds, source/date and derivation, even when the field's selected supporting evidence is null. Distinguish "no record" from "recorded evidence does not establish fit"; show observed transaction ranges separately from provider-stated limits and human-validated restrictions. Expose percentile methods, sample sizes and contributing amounts when applicable. Analysts should be able to verify an assumption's factual inputs without trusting its generated text. Preserve frozen evaluation packets; any assessment of primary-source correctness is separate from rationale faithfulness to supplied inputs.
- Sector vocabulary beyond the current climate-asset labels, if Hyfin's focus widens.
- Enabling roles (arranger, rating agency, FX hedge provider, trustee) are thin in GAIA and not modelled.
- Warm-intro data stays in Supabase and is never imported here; after the cut-over it joins the shortlist by `canonical_id` at query time ([docs/07_sync_back.md](docs/07_sync_back.md)).

## Engineering

- Z3 solves are serialised by a lock (`capstack/verdict.py`), because Z3's default context is not thread-safe. Each solve takes milliseconds, so this costs little today. If parallel throughput matters (many users, or a batch of hundreds of deals), give each worker thread its own `z3.Context`, or run solves in a process pool.
- `kb.mandate_clause.superseded_by` exists for versioning but no code sets it yet: every rebuild regenerates the clauses. When clauses are edited in place (refreshed web research, a corrected value), the new row should point the old one at itself, and the current-clause view should be served by a partial index on `superseded_by is null`.
- Atom types the clause model lacks: borrower type, project stage, minimum credit rating, percentage limits (stake, single-borrower, share of fund) and co-financing conditions such as needing a DFI anchor.

## Infrastructure

- **Hosting.** The pipeline runs locally (FastAPI and Postgres) or in a cloud session. Hyfin's other tools (warm-introductions explorer, portfolio monitor) run on Cloudflare Workers and R2; the compiler has no deployment yet. Once Supabase holds the knowledge layer, the intake, solver and engines can be served from there, and this repository can shrink to that code.
- **More engines.** An LLM reranker over the solver's shortlist and trace, or a hybrid, changes only the backend: it reads `gaia`/`kb` and writes `run.*` under its own `system` name. Compare it on the held-out benchmark ([docs/evaluation.md](docs/evaluation.md)).
- **Repository size.** `data/` is about 175 MB in git history. After the cut-over, the snapshot, dump and private working data can leave the repository; removing them from history needs a separate, deliberate rewrite.
