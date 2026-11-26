"""Reviewed institution-only genesis curation, shared by rebuild and publisher.

The committed projection deliberately excludes source CSV notes, people,
candidate prose and private Warm data. Identity merges are explicit, never fuzzy.
"""
import json
import hashlib
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "data/curation/partner_genesis.json"


def load(path=PATH):
    data = json.loads(Path(path).read_text())
    targets = {r["from_id"]: r["into_id"] for r in data["same_entity_merges"]}
    for source in targets:
        canonical(source, targets)  # reject cycles before changing a database
    return data


def canonical(value, targets):
    seen = set()
    while value in targets:
        if value in seen:
            raise ValueError("Cycle in approved institution merges")
        seen.add(value)
        value = targets[value]
    return value


def resolve_map(idmap, data):
    targets = {r["from_id"]: r["into_id"] for r in data["same_entity_merges"]}
    return {source: (canonical(row[0], targets), *row[1:]) for source, row in idmap.items()}


def upsert_aliases(cur, rows):
    """SQL owns Unicode normalization and the shared generic-label dictionary."""
    data = load()
    blocked = data["invalid_aliases"]
    excluded = {(row["canonical_id"],row["label_sha256"]) for row in data.get("legacy_label_exclusions",[])}
    for cid, alias, kind in rows:
        if not alias or (cid,hashlib.sha256(alias.encode("utf-8")).hexdigest()) in excluded or any(r["canonical_id"] == cid and
                           ((r.get("alias") and r["alias"].casefold() == alias.strip().casefold()) or
                            (r.get("alias_norm") and cur.execute("select gaia.institution_name_norm(%s)", (alias,)).fetchone()[0] == r["alias_norm"]))
                           for r in blocked):
            continue
        cur.execute("""insert into gaia.institution_alias(canonical_id,alias,kind)
                       select %s,%s,%s where gaia.institution_alias_is_identifying(%s)
                       on conflict do nothing""", (cid, alias, kind, alias))


def apply_rejections(cur, data):
    for row in data["invalid_aliases"]:
        cur.execute("""delete from gaia.institution_alias where canonical_id=%s
                       and alias_norm=coalesce(%s,gaia.institution_name_norm(%s))""",
                    (row["canonical_id"], row.get("alias_norm"), row.get("alias")))
    for row in data.get("legacy_label_exclusions",[]):
        cur.execute("""delete from gaia.institution_alias where canonical_id=%s
                       and encode(sha256(convert_to(alias,'UTF8')),'hex')=%s""",
                    (row["canonical_id"],row["label_sha256"]))
