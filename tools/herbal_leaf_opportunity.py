"""Count independent leaf pairs and explicit width words, with no image-text joins."""
from collections import Counter, defaultdict
import re
import sqlite3

from tools.flower_palette_inventory import DATABASE, inventory
from tools.gerard_paired_plate_intake import candidates

WIDTH = {
    "wide": re.compile(r"(?:broa?de?|broad(?:er|est)|wide|wider|widest)"),
    "narrow": re.compile(r"(?:narr?ow(?:e|er|est)?|strait|straite)"),
}
LEAF = re.compile(r"(?:lea[fuve]+s?|leafe|leaves|leaues)")


def width_counts():
    counts = Counter()
    for r in candidates(include_passages=True):
        for section in ("description_words", "remedy_words"):
            words = r[section][:44]
            leaves = [k for k, word in enumerate(words) if LEAF.fullmatch(word)]
            for label, rule in WIDTH.items():
                hits = [k for k, word in enumerate(words) if rule.fullmatch(word)]
                if hits:
                    counts[section, label, "any"] += 1
                if any(abs(i-j) <= 4 for i in hits for j in leaves):
                    counts[section, label, "leaf_context"] += 1
    return counts


def page_lengths():
    groups = defaultdict(dict)
    with sqlite3.connect(DATABASE.as_uri()+"?mode=ro", uri=True) as db:
        for row in inventory():
            if (row["hand"], row["currier"]) != ("1", "A"):
                continue
            readings = dict(db.execute("""
              SELECT source_id,SUM(json_array_length(record_json,'$.segments')) FROM loci
              WHERE folio_group=? AND split=? AND page=? AND source_id IN ('IT','ZL')
              AND locus_type='P0' AND json_extract(record_json,'$.invalid_locus')=0
              GROUP BY source_id""",(row["group"], row["split"], row["page"])))
            if set(readings) != {"IT","ZL"}:
                raise ValueError("Both readings required")
            groups[row["split"], row["group"]][row["page"]] = min(readings.values())
    return groups


if __name__ == "__main__":
    print(dict(width_counts()))
    groups = page_lengths()
    for split in ("train","validation"):
        selected = [v for (s,_),v in groups.items() if s == split]
        for cutoff in (32,44,64,80,100):
            both = sum(len(v) == 2 and min(v.values()) >= cutoff for v in selected)
            print(split, cutoff, "complete pairs", both)
