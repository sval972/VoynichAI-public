"""Measure available leaf pairs and pooled initial frequencies without comparing their two sides."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations
from math import factorial, prod
import json
import re
import sqlite3

from tools.flower_palette_inventory import DATABASE, inventory
from tools.second_sign_opportunity import UNIT


def first_word(record, *, opening=True):
    if bool(record["paragraph_start"])!=opening or record["invalid_locus"] or "truncated" in record["flags"]:
        return None
    segments = record["segments"]
    if segments and re.fullmatch("[a-z]+", segments[0]):
        return segments[0]
    return None


def pairing_support(left, right):
    """Count possible directed tables and their probabilities from unordered margins."""
    if sum(left.values()) != sum(right.values()) or sum(left.values()) > 8:
        raise ValueError("Expected equal, small quire-side margins")
    best = sum((left & right).values())
    rectos = sorted(left.elements())
    tables = Counter()
    favorable = 0
    for versos in permutations(sorted(right.elements())):
        pairs = list(zip(rectos,versos,strict=True))
        favorable += sum(a==b for a,b in pairs) == best
        tables[tuple(sorted(pairs))] += 1
    total = factorial(len(rectos))
    return Fraction(favorable,total), len(tables), Fraction(min(tables.values()),total)


def opportunities(*, second_line=False, quire_counts=False, conditional_support=False,
                  assignment_screen=False):
    pairs = defaultdict(dict)
    with sqlite3.connect(DATABASE.as_uri()+"?mode=ro", uri=True) as db:
        for row in inventory():
            if (row["hand"], row["currier"]) != ("1", "A"):
                continue
            readings = []
            for witness in ("IT","ZL"):
                rows = db.execute("""
                   SELECT record_json FROM loci WHERE folio_group=? AND split=? AND page=?
                   AND source_id=? AND locus_type='P0' ORDER BY
                   CAST(json_extract(record_json,'$.locus_number') AS INTEGER) LIMIT 3""",
                   (row["group"],row["split"],row["page"],witness)).fetchall()
                if not rows:
                    break
                records = [json.loads(raw) for raw, in rows]
                needed = 2 if second_line else 1
                nums = [r["locus_number"] for r in records[:needed+1]]
                if len(nums)!=len(set(nums)):
                    raise ValueError("Required line is not unique")
                if len(records)<needed:
                    break
                readings.append([(r["locus_number"],first_word(r,opening=i==0))
                                 for i,r in enumerate(records[:needed])])
            if len(readings)!=2:
                continue
            by_line = list(zip(*readings,strict=True))
            if any(a[0]!=b[0] or not a[1] or not b[1] for a,b in by_line):
                continue
            words = [(a[1],b[1]) for a,b in by_line]
            for code in ("raw","compound"):
                initials = [tuple(w[0] if code=="raw" else UNIT.match(w)[0] for w in pair)
                            for pair in words]
                if any(a!=b for a,b in initials):
                    continue
                for match in ("initial","word"):
                    if match == "word" and any(a!=b for a,b in words):
                        continue
                    key = row["split"], code, match, row["group"]
                    pairs[key][row["page"]] = initials[-1][0]
    pooled = defaultdict(Counter)
    count = Counter()
    by_quire = defaultdict(Counter)
    margins = defaultdict(lambda: defaultdict(lambda: (Counter(),Counter())))
    need_margins = conditional_support or assignment_screen
    for (split, code, match, group), sides in pairs.items():
        if set(sides) == {group+"r", group+"v"}:
            key = split, code, match
            count[key] += 1
            if quire_counts or need_margins:
                # Quires 1-7 have the physical ranges 1-8, ..., 49-56.
                n = int(group[1:])
                if not 1 <= n <= 56:
                    raise ValueError("Outside the registered collation")
                q = 1+(n-1)//8
                by_quire[key][q] += 1
                if need_margins:
                    left,right = margins[key][q]
                    left[sides[group+"r"]] += 1
                    right[sides[group+"v"]] += 1
            else:
                pooled[key].update(sides.values())
    if assignment_screen:
        from tools.herbal_order_admission_screen import can_pairing_change_decision
        return {key:can_pairing_change_decision(qs.values(), 2 if key[2]=="initial" else 1)
                for key,qs in margins.items()}
    if conditional_support:
        # Within a one-leaf stratum every statistic is fixed. Omit its margins entirely.
        support = {}
        for key,qs in margins.items():
            groups = [pairing_support(*v) for q,v in qs.items() if by_quire[key][q]>1]
            support[key] = tuple(prod(group[i] for group in groups) for i in range(3))
        return support
    if quire_counts:
        return dict(by_quire)
    return {k: (count[k], sorted(hist.values(), reverse=True)) for k,hist in pooled.items()}


if __name__ == "__main__":
    for key, result in sorted(opportunities().items()):
        print(key,result)
