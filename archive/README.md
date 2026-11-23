# Archive

Scripts that have done their job and no longer run as they are. They stay here as the record of how the data was made. Their outputs are committed elsewhere and are still used.

| File | What it did | Its output, still used |
|---|---|---|
| `export_snapshot.py` | Read-only export of the original GAIA tables from Supabase (`v_institutions`, `institutions`, `source_records`, …) into `data/snapshot/2026-11-12/`. Those objects were dropped at the cut-over, so it no longer runs. Imported `scripts/sb.py`. | `data/snapshot/2026-11-12/`, the input to `scripts/build_all.sh` |
| `supabase_cutover.sh`, `supabase_cutover.sql` | The one-time 2026-11-18 cut-over: loaded `gaia` and `kb` into Supabase, dropped the old GAIA tables and created the compatibility views for the warm-intro app ([docs/07_sync_back.md](../docs/07_sync_back.md)). It expects the old tables, so it cannot run again; its pattern (one transaction, saved and recreated dependent views, assertions at the end) is the template for later Supabase changes. | Supabase's `gaia`, `kb` and `public` |
| `classify_deal_direction.py` | One-off LLM pass that decided which party provided the capital in each dossier transaction. | `data/curation/deal_direction.csv`, read by `scripts/load_deals.py` |
| `orphan_candidates.py` | One-off import check: `source_records` names with no institution row, and their closest providers. | `data/curation/orphan_candidates.csv` |

Run them from the repository root if ever needed: their paths assume the old locations, and `export_snapshot.py` needs `scripts/` on the import path.
