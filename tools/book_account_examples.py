"""Invented workshop ticks only. No data arguments, files, fitting or real dates."""
from itertools import product, permutations

# Each row is delivery, payment, return (if any).
lots = {"A": (3, 6, None), "B": (5, 7, None), "R": (2, 4, 4), "N": (8, 9, None)}
# Two original orders and later replacement of one part of the first.
jobs = {"one": (3, 6, 7), "two": (5, 6, 7), "repair": (8, 9, 10)}
# Earliest and latest possible first use, then completion.


def histories():
    for seq in permutations(lots, len(jobs)):
        assignment = dict(zip(jobs, seq))
        if any(lots[lot][2] is not None or lots[lot][0] > jobs[j][1]
               for j, lot in assignment.items()):
            continue
        for death, made, use in product(range(11), repeat=3):
            d, paid, _ = lots[assignment["one"]]
            low, high, end = jobs["one"]
            if 0 <= death <= made <= d <= use <= end and low <= use <= high:
                yield seq, death, made, use, paid


def main():
    rows = list(histories())
    assert {s for s, *_ in rows} == {("A", "B", "N"), ("B", "A", "N")}
    # Independently count weakly ordered integer pairs times allowed first-use ticks.
    for name, arrival in (("A", 3), ("B", 5)):
        group = [r for r in rows if r[0][0] == name]
        assert len(group) == (arrival + 1) * (arrival + 2) // 2 * (7 - arrival)
        assert {u - arrival for _, _, _, u, _ in group} == set(range(7 - arrival))
        assert all(p > arrival for *_, p in group)
    first = ("A", "B", "N")
    assert (first, 0, 0, 3, 6) in rows and (first, 3, 3, 6, 6) in rows
    # Equal death-to-use duration, entirely different stages. Both pay at 6.
    assert {u - p for s, _, _, u, p in rows if s == first} == {-3, -2, -1, 0}
    assert all(s[2] == "N" and "R" not in s for s, *_ in rows)
    # A second imaginary ledger has either of two date conversions for BOTH entries.
    pairs = {(1, 3), (5, 7)}
    assert {finish - issue for issue, finish in pairs} == {2}
    assert {b - a for a, b in product({1, 5}, {3, 7}) if a <= b} == {2, 6}
    print("Invented partial histories 40 + 42, issue-to-end 2 under either calendar")


if __name__ == "__main__":
    main()
