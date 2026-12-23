"""Verify the cross-leaf recurrence table with grouped SQL on the eligible census."""

import json
from pathlib import Path
import sqlite3

BASE = Path(__file__).resolve().parents[1] / "results/E2360"


def audit():
    pages = {}
    for line in (BASE / "census_v1/pages.jsonl").read_bytes().splitlines():
        row = json.loads(line)
        pages[row["page"]] = row["group"]
    observations = json.loads((BASE / "visual_review_v4.json").read_bytes())
    selected = {row["id"] for row in observations["inscriptions"] if row["selection"]}
    producer = json.loads((BASE / "cross_leaf_labels.json").read_bytes())
    receipt = {}
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE caption(id, section, leaf, witness, spelling, attached)")
        for line in (BASE / "census_v1/inscriptions.jsonl").read_bytes().splitlines():
            row = json.loads(line)
            for reading in row["witnesses"]:
                if reading["source_id"] not in {"IT", "ZL"}:
                    continue
                if not reading["strict_tokens"] or any(reading[k] for k in ("flags", "invalid_locus", "alternatives")):
                    continue
                ident = row["inscription_id"]
                db.execute("INSERT INTO caption VALUES(?,?,?,?,?,?)", (
                    ident, row["stratum"], pages[row["page"]], reading["source_id"],
                    json.dumps(reading["strict_tokens"]), ident in selected))
        db.execute("""INSERT INTO caption SELECT id, section, leaf, 'agreed', spelling, attached
                      FROM caption GROUP BY id, section, leaf, spelling, attached
                      HAVING count(DISTINCT witness) = 2""")
        counts = db.execute("""WITH repeated AS (
                         SELECT section, witness, spelling, count(DISTINCT leaf) AS n,
                                count(DISTINCT CASE WHEN attached THEN leaf END) AS owners
                         FROM caption GROUP BY section, witness, spelling)
                         SELECT section, witness, sum(n >= 2), sum(owners >= 2)
                         FROM repeated GROUP BY section, witness ORDER BY section, witness""")
        for section, witness, repeated, attached in counts:
            expected = producer[section][witness]
            assert (repeated, attached) == (expected["cross_leaf_types"], expected["independent_owner_types"])
            receipt.setdefault(section, {})[witness] = dict(repeated_types=repeated, attached_on_two_leaves=attached)
    assert len(receipt) == 2 and all(len(views) == 3 for views in receipt.values())
    (BASE / "cross_leaf_audit.json").write_bytes((json.dumps(receipt, indent=2) + "\n").encode())
    return receipt


if __name__ == "__main__":
    print(audit())
