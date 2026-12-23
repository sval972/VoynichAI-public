"""Locate a line-opening signal in features invariant to explicit local alterations."""
from collections import Counter, defaultdict
from fractions import Fraction
from random import Random
from statistics import mean
import re

from src.corpus.ivtff import BASIC_EVA
from src.statistics.marked_opener_returns import ordinary

FEATURES = ("first_initial", "first_terminal", "second_edges")


def prefix(row):
    if row["locus_id"] == "f111r.14" or not ordinary(row) or row["alphabet"] not in ("Eva-","EvaT"):
        return None
    if any(f in row["flags"] for f in ("drawing_interruption","truncated")):
        return None
    if any(c not in ("$", "%") and not re.fullmatch(r"@[A-Z]=.",c) for c in row["inline_annotations"]):
        return None
    words = row["segments"]
    if len(words) < 2 or not all(BASIC_EVA.fullmatch(w) and "." not in w for w in words[:2]):
        return None
    if not all(x=="certain" for x in row["boundaries"][:2]):
        return None
    return tuple(words[:2])


def select(rows, split):
    pages = defaultdict(list)
    for row in rows:
        v, g, p = row["source_id"], row["folio_group"], row["page"]
        assert v in ("ZL","IT") and split[g]["split"]==row["split"]=="train" and p in split[g]["pages"]
        if g not in ("f1","f116"):
            pages[v,p].append(row)
    views = {v:{} for v in ("ZL","IT")}
    losses = {v:Counter() for v in views}
    for (v,p),records in sorted(pages.items()):
        records.sort(key=lambda r:r["source_line_start"])
        for i,anchor in enumerate(records):
            if not ordinary(anchor) or "$" not in anchor["inline_annotations"]:
                continue
            window = records[i:i+4]
            n = anchor["locus_number"]
            reason = None
            if len(window)<4:
                reason = "page_edge"
            elif p=="f111r" and n<=14<=max(r["locus_number"] for r in window):
                reason = "mask"
            elif [r["locus_number"] for r in window]!=list(range(n,n+4)):
                reason = "coordinates"
            elif not all(ordinary(r) for r in window[1:]):
                reason = "role"
            elif (any("$" in r["inline_annotations"] for r in window[1:])
                  or any("%" in r["inline_annotations"] for r in window[2:])):
                reason = "intervening_boundary"
            if reason:
                losses[v][reason]+=1
                continue
            values = tuple(prefix(r) for r in window[1:])
            if not all(values):
                losses[v]["unclear_prefix"]+=1
                continue
            key = (p,n)
            assert key not in views[v]
            views[v][key] = dict(page=p, group=anchor["folio_group"], anchor=n, words=values)
    left,right=views["ZL"],views["IT"]
    views["common"] = {k:e for k,e in left.items() if k in right and e==right[k]}
    return views,{v:dict(c) for v,c in losses.items()}


def project(words, feature):
    first,second=words
    if feature=="first_initial":
        return first[0]
    if feature=="first_terminal":
        return first[-1]
    assert feature=="second_edges"
    return second[0]+second[-1]


def assess(panel, feature, audit):
    records=[(e["group"],tuple(project(w,feature) for w in e["words"])) for e in panel.values()]
    groups=sorted({g for g,_ in records})
    totals=[Counter(x[k] for _,x in records) for k in range(2)]
    score={}
    for g in groups:
        local=[x for h,x in records if g==h]
        if audit:
            counts=[Counter(x[k] for h,x in records if h!=g) for k in range(2)]
        else:
            counts=[totals[k]-Counter(x[k] for x in local) for k in range(2)]
        def rank(a,b):
            if audit:
                odds=lambda c:Fraction(counts[0][c]+1,counts[1][c]+1)
                diff=odds(a)-odds(b)
            else:
                diff=(counts[0][a]+1)*(counts[1][b]+1)-(counts[0][b]+1)*(counts[1][a]+1)
            return (1 if diff>0 else 0 if diff<0 else .5)
        score[g]=[sum(rank(x[k],x[k+1]) for x in local)/len(local) for k in range(2)]
    if not groups:
        return dict(n=0,groups=0,passes=False)
    values=[(a,b,a-b) for a,b in score.values()]
    overall=[mean(x[i] for x in values) for i in range(3)]
    rng=Random(2355)
    draws=[[],[]]
    for _ in range(2000):
        sample=rng.choices(values,k=len(values))
        for j,k in enumerate((0,2)):
            draws[j].append(sum(s[k] for s in sample)/len(sample))
    intervals=[[sorted(col)[49],sorted(col)[1949]] for col in draws]
    minimum=(min(mean(s[2] for j,s in enumerate(values) if j!=i) for i in range(len(values)))
             if len(values)>1 else None)
    return dict(n=len(records), groups=len(groups), by_group=score, open_accuracy=overall[0],
                placebo_accuracy=overall[1], difference=overall[2], intervals=intervals,
                omission_min=minimum, passes=(len(records)>=40 and len(groups)>=8 and
                overall[0]>=.60 and overall[2]>=.08 and intervals[0][0]>.5 and intervals[1][0]>0
                and minimum>0))


def measure(rows,split,audit):
    views,losses=select(rows,split)
    summary={v:{f:assess(panel,f,audit) for f in FEATURES} for v,panel in views.items()}
    return dict(summary=summary, eligibility=losses,
                ledger={v:list(panel.values()) for v,panel in views.items()})
