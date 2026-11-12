# 04 — The mandate layer (`kb`)

Read this when building the vocabulary, writing clause extractors, or writing the shortlist query. Table shapes are in [db/schema.sql](../db/schema.sql).

> As built, two inputs differ from this description (the regulatory map is by country and licence class, and the priors file carries currency only). See [08_as_built.md](08_as_built.md).

## Starting point

GAIA has almost no structured mandate data. Measured on the 950-row evidence cohort: ticket size 5%, instrument 21% (messy), a sector label 62%, and tenor, currency and exclusions 0%. Most clauses will therefore be extracted, derived from deals, or imputed. The design keeps those three apart.

## Vocabulary (`kb.vocab_term`)

One table, four kinds, each a hierarchy. A clause value matches a deal value when it equals it or is an ancestor of it; `kb.vocab_ancestor` makes that a join.

- **geography**: 11 GAIA markets plus India, Cambodia and Singapore; regions `geo:asean`, `geo:asean_plus_3`, `geo:south_asia`, `geo:east_africa`, `geo:asia`, `geo:africa`, `geo:emerging_markets`, `geo:global`. A country may have more than one region; store the main parent in `parent_id` and extra ancestry directly in `kb.vocab_ancestor`.
- **sector**: the 20 GAIA sector labels as leaves under `sector:power`, `sector:mobility`, `sector:asset_finance`, `sector:adjacent`, all under `sector:climate_assets`. Hyfin only does climate assets; do not add health, real estate or general infrastructure.
- **instrument**: `instr:senior_debt`, `instr:subordinated_debt` (mezzanine), `instr:equity`, `instr:fund_equity`, `instr:guarantee`, `instr:grant_ta`, `instr:insurance`, with `instr:debt` as parent of the two debt terms.
- **currency**: `ccy:hard` (parent of `ccy:usd`, `ccy:eur`, `ccy:jpy`) and `ccy:local` (parent of each market's currency).

Keep it small. Add a term only when a deal brief or a clause needs it.

## Clause semantics

A clause is one typed condition on one provider.

- `polarity = 'allows'` — the provider has done or says it can do this. Never eliminates anyone.
- `polarity = 'only'` — the provider is restricted to this set or range. A deal outside it conflicts.
- `polarity = 'excludes'` — the provider will not do this. A deal inside it conflicts.
- `slot` — the instrument the clause applies to. A ticket range for guarantees differs from one for equity. Null means all instruments.
- `state`: `observed` (backed by a source), `imputed` (from `kb.category_prior`), `searched_not_found` (looked for, nothing found), `quarantined` (failed validation; ignored).
- **No clause for a field means unresolved.** Unresolved is never a conflict.

Every clause carries `as_of`, `captured_at`, `confidence` and `source_kind`. Leave `as_of` null when the date of the fact is unknown; never back-fill it from an import timestamp. `confidence` defaults from `kb.confidence_rule` and may be overridden per clause.

Default confidence by source kind: `stated_mandate` high; `regulatory_rule` high; `observed_deal` high; `interview` medium; `desk_research` medium; `pitchbook` medium; `gaia_field` low; `model_tag` low unless `basis = 'web_research'`; `category_prior` low.

## The two rules that must not be broken

1. **Geography is never a hard gate by default.** `gaia.provider.home_market` records where GAIA filed the institution, not where it invests. Load it as `allows` / `observed` / `gaia_field`. A provider is eliminated on geography only by an `only` or `excludes` clause that is `observed` and validated (for example CGIF: ASEAN+3 only).
2. **Instrument is a set, and is not a hard gate by default.** DFIs, banks, insurers and foundations each use several instruments. The question the solver answers is "can this provider fill this slot of this deal", so the same provider can be eligible for the senior slot and ineligible for the equity slot.

A hard conflict requires all of: polarity `only` or `excludes`; `state = 'observed'`; `validated_at` not null. Everything else affects rank and the list of assumptions, not eligibility.

## Where clauses come from, in order of trust

| Step | Source | Polarity | Applies to |
|---|---|---|---|
| 1 | Interviews and pitchbooks ([05_interviews.md](05_interviews.md)) | any, as stated | interviewed institutions |
| 2 | `regulatory_mandate_map.csv` (32 rows, branch `claude/charming-pasteur-yr9qor` of `GAIA_TARA`) | usually `only` / `excludes` | 32 institutions |
| 3 | Deal history: per investor and instrument, markets seen, and ticket range as the 10th–90th percentile of non-suspect amounts when there are at least 3 deals | `allows` | DFIs and dossier investors |
| 4 | GAIA fields: home market; sector labels with `p ≥ 0.5` (confidence medium if `web_research`, low otherwise); dossier `financing_model`; parseable check sizes | `allows` | all imported |
| 5 | LLM extraction from `description`, `mandate_text`, `research_summary`, dossier write-up. Must return a verbatim quote per clause; reject clauses whose quote is not in the source text | any | focus cohort |
| 6 | `kb.category_prior`, seeded from `category_priors.csv` (18 rows, same branch) | as written, `state = 'imputed'` | all imported, only for fields still empty |

`gaia.dossier.exclude_reason` records a researcher's doubt about relevance to one Hyfin programme. It may lower rank; it must never produce an `excludes` clause or drop a provider.

Human validation (`validated_by`, `validated_at`) is done for the focus cohort only, starting with `only` and `excludes` clauses since those are the ones that can eliminate a provider.

## Shortlist query (the SatIR-style pass)

Per deal slot, among rows with `is_capital_provider = true`: keep every provider with no hard conflict against the deal facts. Then rank by, in order: number of fields with a supporting `observed` clause; home or stated market matches the deal country; sector `p`; deal-history count in that market and instrument. Write survivors to `run.match_result` with `stage = 'shortlist'`.

`kb.provider_mandate_json` gives the same clauses as one JSON object per provider, each value with its four provenance keys, for the LLM and the front end.
