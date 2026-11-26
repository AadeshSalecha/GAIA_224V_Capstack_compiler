"""Project reviewed institution decisions; never admit notes or candidate prose."""
import argparse
import json
from pathlib import Path

from genesis import PATH


def project(source):
    out = {"schema_version":1,"source":"reviewed partner genesis 2026-11-26",
           "same_entity_merges":[],"aliases":[],"invalid_aliases":[],"relations":[],"metadata":[],
           "legacy_label_exclusions":[]}
    for row in source["same_entity_merges"]:
        out["same_entity_merges"].append({key:row[key] for key in ("from_id","into_id","scope_type","country_scope") if key in row})
    for row in source["rows"]:
        for alias in row["existing_alias_associations"]:
            out["aliases"].append({"canonical_id":alias["canonical_id"],"alias":alias["existing_label"],"kind":"genesis_existing"})
    for alias in source["warm_search_aliases"]:
        out["aliases"].append({"canonical_id":alias["canonical_id"],"alias":alias["existing_label"],"kind":"genesis_existing"})
    for row in source["invalid_aliases"]:
        if row["canonical_id"] and "[" not in row["label"]:
            out["invalid_aliases"].append({"canonical_id":row["canonical_id"],"alias":row["label"]})
    for row in source["prior_alias_quarantines"]:
        out["invalid_aliases"].append({"canonical_id":row["canonical_id"],"alias_norm":row["label_norm"]})
    for row in source["related_entity_links"]:
        out["relations"].append({key:row[key] for key in ("subject_id","relation_type","object_id")})
    for row in source["canonical_metadata_overrides"]:
        out["metadata"].append({"canonical_id":row["canonical_id"],"metadata":{key:value for key,value in row["metadata"].items()
                                                                                 if key in ("canonical_name","entity_type","country")}})
    for row in source.get("legacy_label_exclusions",[]):
        out["legacy_label_exclusions"].append({key:row[key] for key in ("canonical_id","label_sha256")})
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reviewed_manifest",type=Path)
    args = parser.parse_args()
    PATH.write_text(json.dumps(project(json.loads(args.reviewed_manifest.read_text())),ensure_ascii=False,indent=2)+"\n")
