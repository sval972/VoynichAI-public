"""Replay the historical Book III readings. Inputs contain no manuscript outcomes."""
import csv
import hashlib
import json
from itertools import product
from pathlib import Path

from tools.carrier_root_calibration import cover


ROOT = Path(__file__).resolve().parents[1]
NOTES = ROOT / "literature/notes"
SOURCE = ROOT / "literature/raw/POLYGRAPHIA"
LETTERS = "ABCDEFGHIKLMNOPQRSTVXYZW"


def expand(spec):
    blocks, _, overrides = spec.partition(" ; ")
    stem, *parts = blocks.split()
    assert len(parts) == 5
    cells = []
    for part in parts:
        template = part if stem == "=" else stem + "#" + part.replace("-", "")
        cells.extend([(template.replace("#", v),) for v in "aeiou"])
    cells.pop()
    for field in overrides.split():
        number, alternatives = field.split("=")
        cells[int(number) - 1] = tuple(alternatives.split("|"))
    return cells


def checked(words):
    roots, witnesses = cover(words)
    # Verify directly from the prefix relation, without using the solver's
    # candidate generator. Disjoint lower witnesses prove the upper is sharp.
    assert all(any(w.startswith(r) and len(w) - len(r) <= 2 for r in roots) for w in words)
    seen = set()
    for w in witnesses:
        permitted = {w[:i] for i in range(len(w) + 1) if len(w) - i <= 2}
        assert not seen.intersection(permitted)
        seen.update(permitted)
    assert len(roots) == len(witnesses)
    return sorted(roots), witnesses


def bounds(cells):
    cases = []
    for words in product(*cells):
        # "~abc" certifies a visible prefix and at most two trailing letters.
        # It can supply an upper-cover root, but is never a lower witness.
        known = [w for w in words if w != "?" and not w.startswith("~")]
        roots, witnesses = checked(known)
        upper_roots = sorted(set(roots) | {w[1:] for w in words if w.startswith("~")})
        unplaced = [l for l, w in zip(LETTERS, words, strict=True) if w == "?"]
        cases.append((len(roots), len(upper_roots) + len(unplaced), {
            "choices": [w for cell, w in zip(cells, words, strict=True) if len(cell) > 1],
            "cover": upper_roots, "disjoint_witness_cells": [LETTERS[words.index(w)] for w in witnesses],
            "fully_charged_cells": unplaced,
        }))
    return min(x[0] for x in cases), max(x[1] for x in cases), [x[2] for x in cases]


def main():
    with (SOURCE / "book_iii_dictionary.csv").open(encoding="utf-8-sig", newline="") as f:
        header, *modern = csv.reader(f, skipinitialspace=True)
    assert "".join(header) == LETTERS.lower().replace("v", "u") and len(modern) == 131
    with (NOTES / "book3_1613_readings.tsv").open(encoding="utf8", newline="") as f:
        readings = list(csv.reader(f, delimiter="\t"))[1:]
    assert len(readings) == 132
    records = []
    for i, (scan, col, spec) in enumerate(readings):
        assert (int(scan), int(col)) == (465 + i // 3, 1 + i % 3)
        cells = expand(spec)
        low, high, cases = bounds(cells)
        row = modern[i] if i < len(modern) else []
        records.append(dict(scan=int(scan), print_page=int(scan)-2, column=int(col),
                            first_row=cells[0][0], csv_record=i+1 if row else None,
                            csv_first=row[0] if row else None,
                            same_rank_matches=sum(w in cell for w, cell in zip(row, cells)),
                            minimum_low=low, minimum_high=high, certificates=cases))
    manifest = json.loads((SOURCE / "bsb_manifest.json").read_bytes())
    images = {}
    for n in range(463, 512):
        images[n] = {
            "url": manifest["items"][n-1]["items"][0]["items"][0]["body"]["id"],
            "sha256": hashlib.sha256((SOURCE / f"p{n}.jpg").read_bytes()).hexdigest(),
        }
    result = dict(minimum_low=sum(x["minimum_low"] for x in records),
                  minimum_high=sum(x["minimum_high"] for x in records),
                  entries=len(records) * len(LETTERS), image_receipts=images, columns=records)
    out = ROOT / "results/E2373/strasbourg_1613_certificate.json"
    out.write_bytes((json.dumps(result, indent=2) + "\n").encode("utf8"))
    print(result["minimum_low"], result["minimum_high"], result["entries"])


if __name__ == "__main__":
    main()
