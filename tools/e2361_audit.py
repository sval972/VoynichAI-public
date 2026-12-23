"""Standalone audit of the masked cohort and simulated evidence. Standard library only."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
from statistics import mean


def read(folder, name):
    path = folder / name
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def rebuild(mask):
    pages = defaultdict(dict)
    for g,p,i,n,start,end in mask:
        assert i not in pages[g,p] and n > 0
        pages[g,p][i] = (n,start,end)
    plan = defaultdict(list)
    lengths = {}
    census = {}
    for (g,p), page in pages.items():
        edges = [i for i in page if i+1 in page and not page[i][2] and not page[i+1][1]]
        for i in edges:
            alternatives = [j+1 for j in edges if j != i and (j-i)%2 == 0]
            if alternatives:
                plan[g].append(((g,p,i),(g,p,i+1),[(g,p,k) for k in alternatives]))
                for index in (i,i+1):
                    lengths[g,p,index] = page[index][0]
    for g, triplets in plan.items():
        internal = sum(n-1 for (leaf,_,_),n in lengths.items() if leaf == g)
        if len(triplets) >= 4 and internal >= 4:
            census[g] = [len(triplets),internal]
    keys = sorted(k for k in lengths if k[0] in census)
    return {g:plan[g] for g in census},keys,lengths,census


def statistics(seq, plan, keys, lengths):
    positions = dict(zip(keys,seq,strict=True))
    assert all(len(s)==lengths[k] and not set(s)-{"0","1"} for k,s in positions.items())
    group_values = {}
    for g, edges in plan.items():
        singles = [int(a!=b) for k,s in positions.items() if k[0]==g for a,b in zip(s,s[1:])]
        real, delta = [], []
        for left,right,wrong in edges:
            end = positions[left][-1]
            outcome = end != positions[right][0]
            real.append(outcome)
            delta.append(outcome - mean(end != positions[alt][0] for alt in wrong))
        group_values[g] = (mean(singles),mean(real),mean(delta))
    return {omit:[mean(v[i] for g,v in group_values.items() if g != omit) for i in range(3)]
            for omit in ("full",*group_values)}


def audit(folder):
    plan,keys,lengths,census = rebuild(read(folder,"mask.json"))
    assert census == read(folder,"support.json")["per_group"]
    cases = read(folder,"known_cases.json.gz")
    saved = read(folder,"known_scores.json.gz")
    truth = read(folder,"known_key.json")
    assert cases.keys() == saved.keys() == truth.keys() and len(cases)==288
    max_error = 0.0
    measured = defaultdict(Counter)
    for case,views in cases.items():
        table = []
        for w in ("ZL","IT"):
            values = statistics(views[w],plan,keys,lengths)
            reference = saved[case]["scores"][w]
            assert values.keys()==reference.keys()
            max_error = max(max_error, max(abs(x-y) for g,row in values.items()
                            for x,y in zip(row,reference[g],strict=True)))
            table.extend(values.values())
        lows, highs = [list(map(f,zip(*table))) for f in (min,max)]
        # Numeric agreement is checked against the exact-rational primary scorer.
        tol = 1e-12
        if lows[0]>=.80-tol and lows[1]>=.80-tol and lows[2]>=.15-tol:
            verdict = "support"
        elif min(highs[:2]) < .80-tol:
            verdict = "reject"
        else:
            verdict = "inconclusive"
        assert verdict == saved[case]["decision"]
        work,_,family = truth[case]
        measured[work,family][verdict] += 1
    grade = read(folder,"calibration.json")
    for (work,family), counts in measured.items():
        expected = "support" if family in ("exact","noisy") else "reject"
        assert counts.total()==24 and grade[work][family]["counts"] == counts
        passed = counts[expected]>=22 and (expected=="support" or counts["support"]<=1)
        assert grade[work][family]["passed"] == passed
    assert max_error < 1e-12
    return {"cases":len(cases),"audited_witness_tables":2*len(cases),
            "groups":len(census),"lines":len(keys),"max_absolute_error":max_error,
            "join_comparisons":sum(len(edges) for edges in plan.values()),
            "internal_transitions":sum(lengths[k]-1 for k in keys),
            "wrong_comparisons":sum(len(wrong) for edges in plan.values() for _,_,wrong in edges),
            "all_cells_pass":all(r["passed"] for work in grade.values() for r in work.values())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("evidence_folder",type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.evidence_folder),indent=2))
