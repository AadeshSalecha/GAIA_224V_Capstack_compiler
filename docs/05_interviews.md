# 05 — Loading the investor interviews

Read this when extracting interview answers into `kb.source_document` and `kb.mandate_clause`.

## What exists

- Drive folder "Tara D2 Structured Interviews", id `1iC5ORYxDFyz3E5AJJpifr6z0UMisHCq0`. Read-only.
- `Individual Interviews/`: 29 `.docx` files, one per institution, named `NN-Institution.docx`. Each holds verbatim quotes under 16 investor questions and 15 market-expert questions, or "No relevant discussion found".
- A Trend Synthesis doc, the question set (`CORE Investor Interview Questions.docx`) and a tracker sheet (`Tara Investor Engagement`). About 25 further targets in the tracker were never interviewed and have no data.
- The questions were written for Hyfin's CORE initiative, not as a mandate form. The ones that map to mandate fields are A03 (ticket, returns, tenor, currency, geography, instrument), A04 (internal bucket), A05 (local vs hard currency), A14 (instruments) and A15 (constraints).

Only 12 of the 29 files have been read in full so far; the extraction pass must read all 29.

## Source kind per file

Set `kb.source_document.kind` honestly, because it drives confidence:

| Kind | Files (as identified so far) |
|---|---|
| `interview` (recorded call or written notes) | BII, PIDG, OCB, IFC, Standard Chartered, Alterra, ADB and most others |
| `pitchbook` (no interview; states capability, not appetite) | CGIF, MIGA, NCGCL, Green Guarantee Company |
| `desk_research` | MUFG |

Check each remaining file and classify it the same way.

## Not capital providers

CPI is a think tank; it is kept in the database as an ecosystem organisation (`is_capital_provider = false`) at the owner's request. Electrum and Ecofy are originators (borrowers). Create `source_document` rows for them but no mandate clauses. Their content may be useful as deal-side context only.

## Resolving institutions to `canonical_id`

Use `data/curation/id_lookup.csv` (`list = 'interview'`), then the resolution steps in [02_merge_and_aliases.md](02_merge_and_aliases.md). Add the interview's short name as an alias with `kind = 'interview_name'`. An institution that is `not_in_gaia` gets no clauses; list it in the import log and in the roadmap.

Lookup results as of 2026-11-11:

| Result | Institutions | What to do |
|---|---|---|
| One clear entity row | IFC, BRAC Bank, City Bank, HSBC, DBS, BCA, UOB, MUFG, ADB, New Development Bank, BIDV, GuarantCo, CGIF, MIGA, NCGCL, Lightrock, LeapFrog, Electrum | Use it |
| Several rows, merged by the merge map | BII, AIIB, OCB, PT SMI, Dhamana | Use the merged primary |
| Only a country-tagged row, no global parent | FMO and GCF (Pakistan-tagged), PIDG (Bangladesh-tagged) | Use that row; its `home_market` is where GAIA filed it, not its mandate |
| Only local subsidiary rows | Standard Chartered | Attach clauses to the subsidiary in the market the interview covered; record the choice in the clause note |
| Name-only global rows, identity unconfirmed | Alterra | Confirm before attaching clauses |
| Kept as an ecosystem organisation, not a provider | CPI | Source document only; no clauses |
| Added by this project | Green Guarantee Company → `G224-00005` in `data/curation/new_providers.csv` | Use the new row |
| Not in GAIA | Monetary Authority of Singapore / FAST-P, Ecofy | No clauses; log them |

## Extraction rules

- One clause per stated fact, with a verbatim `evidence_quote` (under 40 words) and the `source_document_id`.
- `as_of` is the interview date when the file states one, else null. All files were generated on 2026-09-17; that is `captured_at`, not `as_of`.
- A past deal used as an example ("we did a $20M loan to X") is `polarity = 'allows'`. Only an explicit limit ("we cannot go below $10M", "ASEAN+3 only") is `only` or `excludes`.
- Where one institution states several instruments, write one clause per instrument and set `slot` on any ticket, tenor or currency clause that belongs to a specific instrument.
- Extracted clauses start with `validated_at` null. They cannot eliminate a provider until a human validates them.

## Privacy

The files name individuals, with work contact details and candid remarks about third parties. Store only the clause, the short quote, the document title and the Drive file id. Never copy document bodies, personal names or contact details into the database or the repository. Anything interview-derived that is written to disk goes under `data/private/`, which is git-ignored.

## PIDG, GuarantCo and Dhamana

One Drive file, `02-PIDG-Guarantco-Dhamana.docx`, covers three distinct entities. The disambiguated record, with every statement tagged as transcript-backed, secondary or corrected, is in `data/private/interviews/pidg_guarantco_dhamana.md`. Read its top section first.

Raw sources (Granola; read in full on 2026-11-11):

| Source | Date | Speaker role | Use for |
|---|---|---|---|
| "30 min with Billy (…)" — first note | 2026-05-18 | PIDG executive who builds onshore guarantee companies and sits on Dhamana's credit committee and board | PIDG group; not Dhamana's own mandate |
| "30 min with Billy (…)" — second note | 2026-09-15 | Dhamana CEO | Dhamana |

The Drive file contains only the May call. Create one `kb.source_document` per Granola note, with `kind = 'interview'`, `doc_date` as above and the Granola meeting id as `ref` (ids are in the private file).

What to load:

- **PIDG (group)** — transcript-backed, `allows`: local-currency credit guarantees as the main instrument; broad infrastructure including distributed energy and EVs; works through standalone onshore guarantee companies; technical assistance only alongside its own balance-sheet commitment, repaid as an interest-free loan. No ticket, tenor, pricing or exclusion was stated, so write no such clauses.
- **GuarantCo** — no first-person statement exists in any source. Write no clauses.
- **Dhamana** — transcript-backed from the CEO: fees are risk-based; indicative capacity of USD 10–15M, or USD 15–20M with a junior tranche of about USD 5M above it; junior capital must have principal at risk. These were said about a hypothetical Hyfin structure, so load the ticket range as `allows` with a note, not as a mandate limit.
- **Dhamana, still secondary** — countries (Kenya, Uganda, Rwanda, Tanzania), local currency and tenor up to 15 years come from Hyfin's Drive notes, not from either transcript. Load at `confidence = 'medium'` with `source_kind = 'desk_research'`.

Do not load:

- The roughly 1.5% fee, the 60:40 fee split and the pari passu structure. They describe a Cambodia facility raised by Hyfin in the conversation, not Dhamana's terms.
- Anything from Hyfin's draft letter of intent.
- The Cambodia USD 10M SME re-guarantee facility as a ticket for any of the three; the entity holding it is not named.

Still unresolved: an earlier Dhamana CEO call (Drive note dated 2026-06-21) has no Granola recording; entity names are garbled in the transcripts and were read from context only.
