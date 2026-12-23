"""Verify the custodian's Latin-only counts without emitting any chapter key."""
import hashlib
import json
from pathlib import Path

from fuchs_discovery_layout import FILES

PRIVATE = FILES / "latin_census"
PUBLIC = Path("results/preparation/20261203_fuchs_latin_census")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit():
    book=json.loads((PRIVATE/"custody_ledger.json").read_bytes())
    receipts=json.loads((PRIVATE/"sources.json").read_bytes())
    assert len({r["id"] for r in receipts})==len(receipts)
    for r in receipts:
        f=PRIVATE/(str(r["id"])+".jpg")
        assert f.stat().st_size==r["bytes"] and sha(f)==r["sha256"]
    for f,h in book["evidence"].items():
        assert sha(PRIVATE/f)==h
    cases=book["verified_chapters"]
    assert len({c["chapter"] for c in cases})==len(cases)
    assert all(25<=c["chapter"]<=343 and len(set(c["plates"]))==2 for c in cases)
    flat=[p for c in cases for p in c["plates"]]
    assert len(flat)==len(set(flat)) and set(flat)<={r["id"] for r in receipts}
    reserve=book["first_roster"]
    assert len(reserve)==11 and sum(i["plates"] for i in reserve)==14
    assert all(i["qualified"] is False for i in reserve)
    assert len(book["page_disposition"])==822
    dense=sum(r["dense_prose"] for r in book["page_disposition"])
    direct=sum(r["qualifier_candidate"] for r in book["page_disposition"])
    out={"reserve_chapters":len(reserve),"reserve_verified":0,
         "separate_census_chapters":343-25+1,"pages_from_first_heading_to_last_plate":822,
         "complete_verified_chapters":len(cases),"conservative_distinct_groups":len({c["cluster"] for c in cases}),
         "other_chapters_without_verified_pair":319-len(cases),"upper_without_any_layout_assumption":319,
         "source_layout_dense_prose_pages":dense,"upper_for_dedicated_pages_under_dense_prose_rule":(822-dense)//2,
         "upper_groups_under_conservative_cluster_and_chapter_only_rule":319-len(cases)+len({c["cluster"] for c in cases}),
         "remaining_region_level_positive_leads":sum(r["candidate_unresolved"] for r in book["page_disposition"]),
         "direct_OCR_candidate_pages":direct,
         "latin_region_count_entire_acquisition":len(receipts),"region_bytes":sum(r["bytes"] for r in receipts),
         "source_dossier_sha256":sha(PRIVATE/"custody_ledger.json"),"source_receipts_sha256":sha(PRIVATE/"sources.json"),
         "original_latin_alto_sha256":sha(FILES/"543675.xml"),"original_latin_manifest_sha256":sha(FILES/"543675.json")}
    print(json.dumps(out,sort_keys=True,indent=2))
    return out


if __name__=="__main__":
    result=audit()
    dest=PUBLIC/"source_only_counts.json"
    if dest.exists():
        assert json.loads(dest.read_bytes())==result
    else:
        dest.write_text(json.dumps(result,indent=2)+"\n")
