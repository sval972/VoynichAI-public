"""Cross-read printed Book III carriers using the frozen, uncorrected modern key."""
from collections import Counter, defaultdict
import csv
import hashlib
import re

from tools.book_iii_print_certificate import LETTERS, NOTES, ROOT, SOURCE, expand


OUT = ROOT / "results/E2373/strasbourg_1613_row_lookup.tsv"
# Physical scan, column, rank -> literal selector; all other selectors read
# in the usual 24-letter order. These overrides never enter either index.
SELECTORS = {(474, 3, 23): "X", (480, 2, 23): "Y", (485, 3, 24): "Z"}


def uncertainty(scan, col, rank, variants):
    if len(variants) > 1 or any(w == "?" or w.startswith("~") for w in variants):
        return "incomplete/alternative source reading"
    if (scan, col) == (490, 1):
        return "two project print readings differ on s/f throughout the column"
    if (scan, col, rank) in {(468, 3, 12), (468, 3, 14), (469, 3, 6),
                             (469, 3, 7), (469, 3, 9), (469, 3, 10), (484, 3, 20)}:
        return "nasal stroke; final letter inferred"
    if (scan, col, rank) == (489, 1, 10):
        return "internal gap in be dun"
    if (scan, col, rank) == (469, 1, 22):
        return "damaged or open e/c"
    return ""


def key_data():
    path = SOURCE / "book_iii_dictionary.csv"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "fe3f24a46dbc6b655eab8dbbd75addf84ee4a7dbd387ad802af75d02edfe5b4d")
    with path.open(encoding="utf-8-sig", newline="") as f:
        selectors, *records = csv.reader(f, skipinitialspace=True)
    assert len(records) == 131 and len(set(selectors)) == len(selectors) == 24
    assert all(len(r) == 24 and all(re.fullmatch("[a-z]+", w) for w in r) for r in records)
    return selectors, records


def index(records, selectors):
    words = defaultdict(list)
    for record in records:
        for letter, word in zip(selectors, record, strict=True):
            words[word].append(letter)
    return words


def grade(hits, truth):
    candidates = set(hits)
    if not candidates:
        return "no candidate"
    if len(candidates) == 1:
        return "correct unique" if truth in candidates else "wrong unique"
    return "multiple including truth" if truth in candidates else "multiple excluding truth"


def main():
    selectors, records = key_data()
    columns = [index([r], selectors) for r in records]
    pooled = index(records, selectors)
    counts = defaultdict(Counter)
    with (NOTES / "book3_1613_readings.tsv").open(encoding="utf8") as f:
        _, *readings = csv.reader(f, delimiter="\t")
    with OUT.open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(["scan", "column", "rank", "printed_selector", "collation_reading",
                         "uncertainty", "known_rows", "known_key_cells", "known_verdict",
                         "unknown_rows", "unknown_key_cells", "unknown_verdict"])
        for i, (scan, col, blocks) in enumerate(readings):
            scan, col = int(scan), int(col)
            assert (scan, col) == (465+i//3, 1+i%3)
            for rank, variants in enumerate(expand(blocks), 1):
                printed = SELECTORS.get((scan, col, rank), LETTERS[rank-1])
                truth = printed.lower().replace("v", "u")
                reason = uncertainty(scan, col, rank, variants)
                row = [scan, col, rank, printed, "|".join(variants), reason]
                for mode, dictionary in (("known", columns[i] if i < len(columns) else None),
                                         ("unknown", pooled)):
                    if dictionary is None or reason:
                        verdict = "column unavailable" if dictionary is None else "unresolved"
                        row.extend(["", "", verdict])
                    else:
                        hits = dictionary.get(variants[0], [])
                        verdict = grade(hits, truth)
                        row.extend(["".join(sorted(set(hits))), len(hits), verdict])
                    counts[mode][verdict] += 1
                writer.writerow(row)
    for mode, tally in counts.items():
        assert sum(tally.values()) == 3168
        print(mode, sorted(tally.items()))


if __name__ == "__main__":
    main()
