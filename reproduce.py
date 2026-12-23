"""Recalculate selected VoynichAI results from the accompanying evidence tables."""
import argparse
import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def rows(name):
    with (DATA / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def profile(signs):
    """Return the multiplicities that survive any one-to-one renaming."""
    return tuple(sorted(Counter(signs).values(), reverse=True))


def requirements(panels):
    """Each row starts with a profile and gives counts for the same panels."""
    return {row["profile"]: max(int(v) for k, v in row.items() if k != "profile")
            for row in panels}


def compatible(left, right, minimum_period):
    """At least one pair of counts agrees modulo some period >= minimum_period."""
    # For a nonzero difference, the largest possible divisor is the difference.
    return any(a == b or abs(a - b) >= minimum_period for a in left for b in right)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slots", type=int, default=30, help="proposed list size")
    args = parser.parse_args()
    if args.slots < 0:
        parser.error("list size must be nonnegative")

    print("E030   Line endings among token endings")
    for r in rows("positions.csv"):
        share = int(r["line_final"]) / int(r["token_final"])
        print(f"  {r['reading']} {r['sign']}   {share:.2%}")

    print("E128   Gain in bits per initial from rounded losses")
    for r in rows("losses.csv"):
        gain = Decimal(r["context"]) - Decimal(r["qy"])
        print(f"  {r['view']}   {gain:+.6f}")

    print("E2365  Could these two intervals share a counter transition?")
    for r in rows("tally.csv"):
        left = range(int(r["a_min"]), int(r["a_max"]) + 1)
        right = range(int(r["b_min"]), int(r["b_max"]) + 1)
        ok = compatible(left, right, int(r["min_period"]))
        print(f"  Rows {r['a']} and {r['b']}   {'possible' if ok else 'no'}")

    panels = rows("profiles.csv")
    total = sum(int(v) for row in panels for k, v in row.items() if k != "profile")
    floor = sum(requirements(panels).values())
    print(f"E2404  {total} captions require at least {floor} slots")
    print(f"  {args.slots} slots require at least {max(0, floor - args.slots)} exceptions")


if __name__ == "__main__":
    main()
