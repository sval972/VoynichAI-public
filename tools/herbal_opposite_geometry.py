"""Opposite-side offer ceilings. One released geometry projection only."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import json


def main():
    raw = Path("results/preparation/phase1/herbal_geometry.json").read_bytes()
    assert sha256(raw).hexdigest() == "fa679a9803eb8eeb23de9208a671cb54038564ff86a8c559d26ac870f959852b"
    pages = json.loads(raw)["pages"]
    sides = defaultdict(dict)
    sheets, splits, index = {}, {}, {}
    for row in pages:
        i, face, sheet, split = row["leaf"], row["side"], tuple(sorted(row["sheet"])), row["split"]
        assert 1 <= i <= 66 and face in ("r", "v") and split in ("train", "validation")
        assert row["individual_canvas"] and row["shared_metadata"]
        it, zl = row["records"]
        assert (it[0], zl[0]) == ("IT", "ZL") and it[1:3] == zl[1:3]
        assert face not in sides[i] and i in sheet and len(set(sheet)) == len(sheet) in (1, 2)
        for k in sheet:
            assert index.setdefault(k, sheet) == sheet
        sheets[i] = sheet
        assert splits.setdefault(i, split) == split
        sides[i][face] = tuple(it[1:3])
    both = {i for i in sides if set(sides[i]) == {"r", "v"}}
    assert len(both) == len(pages) - len(sides)
    print("sides leaves sheets both", len(pages), len(sides), len(set(sheets.values())), len(both))
    print("single sides", Counter(next(iter(sides[i].items())) for i in sides.keys() - both))
    populations = defaultdict(set)
    for i in both:
        a, b = sides[i]["r"], sides[i]["v"]
        populations["all"].add(i)
        tag = "/".join(a) if a == b else "/".join(a) + "->" + "/".join(b)
        populations[tag].add(i)
        populations[tag + " " + splits[i]].add(i)
    for tag, cohort in sorted(populations.items()):
        weights = Counter(sheets[i] for i in cohort)
        offers = [sum(sheets[j] != sheets[i] for j in cohort) for i in cohort]
        n = len(cohort)
        assert sum(offers) == n*n - sum(k*k for k in weights.values())
        assert len(weights) == n - sum(len(set(s) & cohort) == 2 for s in set(index.values()))
        assert set(offers) == {n-k for k in weights.values()}
        print(tag, "leaves sheets double paired-split-mixed rivals min max directed",
              n, len(weights), sum(v == 2 for v in weights.values()),
              sum(len({splits[j] for j in s if j in cohort}) == 2 for s in weights),
              min(offers), max(offers), sum(offers))


if __name__ == "__main__":
    main()
