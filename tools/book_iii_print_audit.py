"""Audit the historical certificate with a separate exhaustive set-cover solver."""
import csv
import json
from functools import cache
from itertools import product

from tools.book_iii_print_certificate import LETTERS, NOTES, ROOT, expand


def minimum(words):
    # Branch on the root serving one uncovered word. Roots that cover exactly
    # the same remaining words lead to a single subproblem.
    options = {word: {word[:n] for n in range(max(0, len(word)-2), len(word)+1)}
               for word in words}

    @cache
    def solve(remaining):
        if not remaining:
            return 0
        anchor = min(remaining)
        children = {frozenset(w for w in remaining if r not in options[w])
                    for r in options[anchor]}
        return 1 + min(solve(child) for child in children)

    return solve(frozenset(words))


def main():
    report = json.loads((ROOT / "results/E2373/strasbourg_1613_certificate.json").read_bytes())
    with (NOTES / "book3_1613_readings.tsv").open(encoding="utf8") as f:
        header, *rows = csv.reader(f, delimiter="\t")
    totals = [0, 0]
    for (scan, column, reading), record in zip(rows, report["columns"], strict=True):
        assert [int(scan), int(column)] == [record["scan"], record["column"]]
        cells = expand(reading)
        lows, highs = [], []
        for words, cert in zip(product(*cells), record["certificates"], strict=True):
            assert [w for w, cell in zip(words, cells) if len(cell) > 1] == cert["choices"]
            assert [l for l,w in zip(LETTERS,words) if w == "?"] == cert["fully_charged_cells"]
            known = [w for w in words if w != "?" and not w.startswith("~")]
            roots = cert["cover"]
            assert all(any(w.startswith(r) and len(w)-len(r) <= 2 for r in roots) for w in known)
            assert all(w[1:] in roots for w in words if w.startswith("~"))
            low = minimum(known)
            witness = [words[LETTERS.index(l)] for l in cert["disjoint_witness_cells"]]
            assert len(witness) == minimum(witness) == low
            lows.append(low)
            highs.append(len(roots) + words.count("?"))
        bounds = min(lows), max(highs)
        assert bounds == (record["minimum_low"], record["minimum_high"])
        for i in (0, 1):
            totals[i] += bounds[i]
    assert totals == [report["minimum_low"], report["minimum_high"]]
    assert len(rows) == 132 and len(rows)*len(LETTERS) == report["entries"] == 3168
    print(f"Audited {len(rows)} historical columns. Sum of minimum covers: {totals}.")


if __name__ == "__main__":
    main()
