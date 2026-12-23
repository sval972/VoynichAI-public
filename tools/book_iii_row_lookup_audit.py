"""Check the released cell ledger by a linear scan of the untouched modern CSV."""
from collections import Counter
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEY = ROOT / "literature/raw/POLYGRAPHIA/book_iii_dictionary.csv"
LEDGER = ROOT / "results/E2373/strasbourg_1613_row_lookup.tsv"


def main():
    with KEY.open(encoding="utf-8-sig") as f:
        header, *records = csv.reader(f, skipinitialspace=True)
    entries = [(c, letter, word) for c, record in enumerate(records, 1)
               for letter, word in zip(header, record, strict=True)]
    assert len(entries) == 3144
    with LEDGER.open(encoding="utf8") as f:
        ledger = list(csv.DictReader(f, delimiter="\t"))
    assert len(ledger) == 3168
    totals = Counter()
    for serial, row in enumerate(ledger):
        column = serial // 24 + 1
        assert (int(row["scan"]), int(row["column"]), int(row["rank"])) == (
            465 + serial // 72, 1 + serial // 24 % 3, 1 + serial % 24)
        word = row["collation_reading"]
        truth = row["printed_selector"].lower().replace("v", "u")
        for mode in ("known", "unknown"):
            if mode == "known" and column == 132:
                result = "column unavailable"
            elif row["uncertainty"]:
                result = "unresolved"
            else:
                hits = [letter for c, letter, form in entries
                        if form == word and (mode == "unknown" or c == column)]
                labels = set(hits)
                assert int(row[mode+"_key_cells"]) == len(hits)
                assert set(row[mode+"_rows"]) == labels
                if not labels:
                    result = "no candidate"
                elif labels == {truth}:
                    result = "correct unique"
                elif len(labels) == 1:
                    result = "wrong unique"
                else:
                    result = "multiple including truth" if truth in labels else "multiple excluding truth"
            assert result == row[mode+"_verdict"]
            totals[mode, result] += 1
    print("Verified both lookups on all", len(ledger), "physical cells.", sorted(totals.items()))


if __name__ == "__main__":
    main()
