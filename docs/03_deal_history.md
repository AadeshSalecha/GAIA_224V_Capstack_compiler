# 03 — Deal history

Read this when loading `gaia.deal_history`. Two sources share one table.

## Source A: GAIA dossier transactions

- Supabase `public.transactions`, 523 rows, `source = 'gaia_dossier'`.
- Six markets (Vietnam, Philippines, Thailand, Bangladesh, Pakistan, Japan).
- `amount`, `currency`, `deal_year` and `instrument` are free text, and many cells literally say `not verified`. Treat that string as null.
- Only 68 amounts are purely numeric, with mixed units (for example `USD_M`, `BDT_Cr`). Convert only when the unit is unambiguous; otherwise leave `amount_usd` null and keep `amount_raw`.
- `deal_year` is a four-digit year in 199 rows.
- `confidence` upstream is one constant value on every row, so it carries no information. Set `confidence = 'medium'`.
- Both investor and counterparty carry a `canonical_id` in 162 rows.

## Source B: public DFI disclosures

- File: `data/dfi_dashboard/dfi_transactions_tara.csv` on `main` of `AadeshSalecha/GAIA_TARA`. 1,047 rows, `source = 'dfi_dashboard'`.
- Origin: the Growth Firms Alliance DFI Transaction Dashboard, a third-party compilation of public disclosures from DFIs, downloaded 2026-07-12. It is someone else's database, so treat names as unresolved until matched.
- Twelve DFIs appear: IFC 592, DFC 125, FMO 111, BII 42, Norfund 41, Proparco 33, DEG 29, BIO 20, Finnfund 18, Swedfund 18, IFU 12, SIFEM 6. All twelve exist in GAIA; resolve them with `data/curation/id_lookup.csv`.
- Six markets: Indonesia 263, Bangladesh 201, Vietnam 201, Pakistan 179, Philippines 132, Thailand 71. No Japan.
- Clients are borrowers. Resolve `client_name` to `counterparty_id` where a provider matches ([02_merge_and_aliases.md](02_merge_and_aliases.md)); leave null otherwise.

Column mapping:

| Local | DFI file column |
|---|---|
| `source_ref` | `project_id` |
| `investor_name` | `dfi_source` |
| `counterparty_name` | `client_name` |
| `country` | `country_standardized` |
| `sector_raw` | `sector_standardized` |
| `instrument_raw` | `investment_type_standardized` |
| `amount_usd`, `amount_raw` | `commitment_amount_usd`, `commitment_amount_original` |
| `currency_raw` | `commitment_currency` |
| `deal_date` | `signing_date`, else `approval_date` |
| `status` | `status_standardized` |
| `source_url` | `project_url` |

Instrument mapping to `kb.vocab_term`: Loan → `instr:senior_debt` (the file does not separate senior from subordinated; record that in `notes`), Equity → `instr:equity`, Fund Investment → `instr:fund_equity`, Guarantee → `instr:guarantee`, Technical Assistance → `instr:grant_ta`, Insurance → `instr:insurance`. `Other` and blank stay null.

Set `confidence = 'high'`: these are the DFIs' own disclosures.

## Filters and caps (also stated in the README)

| Rule | Reason | Effect on the DFI file |
|---|---|---|
| Drop deals dated before 2000-01-01 | Mandates and instruments from the 1970s–1990s do not describe a DFI today | Removes about 117 rows |
| Keep undated deals, with `deal_date` null | They still show instrument and market | 51 rows |
| `amount_usd = 0` → null | A zero commitment is a missing value | few rows |
| `amount_usd > 1,000,000,000` → set `amount_suspect = true` | A single commitment above USD 1 billion in these markets is implausible; the file has one at USD 7 billion for a trade-finance line | Row is kept; excluded from every ticket statistic |
| `duplicate_flag = 'program_facility'` → `amount_suspect = true` | Programme-level totals double-count the deals under them | 5 rows |

The same date floor and cap apply to Source A.

## What deal history is used for

It is evidence about the **investor**, not the client. For each investor it gives observed instruments, observed markets and an observed ticket range. Those become `kb.mandate_clause` rows with `source_kind = 'observed_deal'` and `polarity = 'allows'`, never `only` or `excludes`: a DFI that has only lent in Vietnam is not thereby barred from equity or from Indonesia. Derivation rules are in [04_mandate_layer.md](04_mandate_layer.md).
