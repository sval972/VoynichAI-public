"""Recount label locations on the public transcription subset. No image matching."""
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from src.corpus.campaign_atlas import index_atlas

CORPUS = Path(__file__).resolve().parent / "corpus"


def count_labels(root=CORPUS):
    groups = json.loads((root / "groups.json").read_bytes())
    if Counter(groups.values()) != {"train": 47, "validation": 27}:
        raise ValueError("Unexpected development inventory")
    manifest = {g: {"split": split, "pages": set()} for g, split in groups.items()}
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE loci(folio_group,page,split,source_id,transcriber,"
                   "locus_type,locus_id,record_json, UNIQUE(source_id,locus_id,transcriber))")
        for code in ("IT", "ZL", "CD", "FG", "GC"):
            with (root / f"{code}.jsonl").open(encoding="utf8") as records:
                for line in records:
                    row = json.loads(line)
                    group = row["folio_group"]
                    if row["source_id"] != code or groups.get(group) != row["split"]:
                        raise ValueError(f"Inconsistent source or split in {code}")
                    manifest[group]["pages"].add(row["page"])
                    db.execute("INSERT INTO loci VALUES(?,?,?,?,?,?,?,?)",
                               (group, row["page"], row["split"], code, row["transcriber"] or "",
                                row["locus_type"], row["locus_id"], line))
        pages, labels = index_atlas(db, manifest)
    return len(pages), Counter(label["stratum"] for label in labels)


if __name__ == "__main__":
    panels, counts = count_labels()
    print(f"Public subset only: {panels} panels, {sum(counts.values())} label locations")
    for section, count in sorted(counts.items()):
        print(section, count)
    if panels != 169 or counts != {"zodiac": 254, "pharmaceutical": 119}:
        raise SystemExit("Unexpected public census. Check the distributed records and edition.")
