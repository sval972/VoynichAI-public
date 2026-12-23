"""Development-only inventory. The split manifest defines every permitted page."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sqlite3


ROOT = Path(__file__).resolve().parents[2]
STRATA = {"Z": "zodiac", "P": "pharmaceutical"}
SPECIAL = {"f57v": "ring", "f116v": "marginalia"}


def index_atlas(connection, manifest):
    allowed = [(g, page, info["split"]) for g, info in manifest.items()
               if info["split"] in {"train", "validation"} for page in info["pages"]]
    connection.execute("CREATE TEMP TABLE eligible(g, page PRIMARY KEY, split)")
    connection.executemany("INSERT INTO eligible VALUES(?,?,?)", allowed)
    joined = " FROM loci l JOIN eligible e ON (l.folio_group,l.page,l.split)=(e.g,e.page,e.split)"
    sections = defaultdict(set)
    for page, code in connection.execute("SELECT DISTINCT l.page,json_extract(l.record_json,'$.page_variables.I')" + joined):
        if code:
            sections[page].add(code)
    inventory = []
    scopes = {}
    for group, page, split in sorted(allowed):
        codes = sections[page]
        stratum = STRATA.get(next(iter(codes))) if len(codes) == 1 else None
        inventory.append(dict(group=group, page=page, split=split, illustration_codes=sorted(codes),
                              stratum=stratum, special_role=SPECIAL.get(page), section_uncertain=len(codes) != 1))
        if stratum:
            scopes[page] = stratum
    # Only labels on the registered strata. Keep every raw witness and its locator.
    connection.execute("CREATE TEMP TABLE selected(page PRIMARY KEY)")
    connection.executemany("INSERT INTO selected VALUES(?)", [(p,) for p in scopes])
    labels = defaultdict(list)
    query = ("SELECT l.record_json" + joined + " JOIN selected s ON s.page=l.page"
             " WHERE substr(l.locus_type,1,1)='L' ORDER BY l.page,l.locus_id,l.source_id,l.transcriber")
    for (data,) in connection.execute(query):
        r = json.loads(data)
        labels[r["page"], r["locus_id"]].append({k: r[k] for k in (
            "source_id","source_sha256","locus_type","transcriber","locator","raw_text","flags",
            "invalid_locus","boundaries","strict_tokens","alternatives","source_line_start","source_line_end")})
    relations = [dict(page=p, inscription_id=l, stratum=scopes[p], witnesses=w,
                      owner=None, decision="abstain", basis="transcription locator only")
                 for (p,l),w in labels.items()]
    counts = Counter(row["page"] for row in relations)
    for row in inventory:
        row["label_locators"] = counts[row["page"]] if row["stratum"] else None
    return inventory, relations


def main():
    manifest = json.loads((ROOT / "data/metadata/folio_split.json").read_bytes())
    assert Counter(i["split"] for i in manifest.values()) == {"train":47,"validation":28,"test":26}
    with sqlite3.connect((ROOT / "data/processed/corpus.sqlite3").as_uri() + "?mode=ro", uri=True) as db:
        pages, relations = index_atlas(db, manifest)
    output = ROOT / "results/E2360/census_v1"
    output.mkdir(parents=True, exist_ok=True)
    for name, data in (("pages",pages), ("inscriptions",relations)):
        (output / (name + ".jsonl")).write_bytes(b"".join(
            (json.dumps(r, ensure_ascii=True, sort_keys=True) + "\n").encode() for r in data))
    print(Counter(r["stratum"] for r in pages), Counter(r["stratum"] for r in relations))
    print("Unclassified", [r["page"] for r in pages if r["section_uncertain"]])


if __name__ == "__main__":
    main()
