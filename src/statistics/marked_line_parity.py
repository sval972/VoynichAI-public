"""Test whether an early line-initial contrast recurs later in the same stretch."""
from collections import Counter, defaultdict
from fractions import Fraction
from math import log2
from random import Random
from statistics import mean
import re

from src.statistics.marked_opener_returns import ordinary

SIGNS = frozenset("abcdefghijklmnopqrstuvxyz")


def initial(row):
    if row["locus_id"]=="f111r.14" or not ordinary(row) or row["alphabet"] not in ("Eva-","EvaT"):
        return None
    if any(k in row["flags"] for k in ("drawing_interruption","truncated")):
        return None
    if any(c not in ("%","$") and not re.fullmatch(r"@[A-Z]=.",c) for c in row["inline_annotations"]):
        return None
    head = row["segments"][0] if row["segments"] else ""
    return head[0] if head and head[0] in SIGNS else None


def select(rows,split):
    pages=defaultdict(list)
    for r in rows:
        g,p,v=r["folio_group"],r["page"],r["source_id"]
        assert split[g]["split"]==r["split"]=="train" and p in split[g]["pages"] and v in ("ZL","IT")
        if g not in ("f1","f116"):
            pages[v,p].append(r)
    views={v:{} for v in ("ZL","IT")}
    losses={v:Counter() for v in views}
    for (v,p),records in sorted(pages.items()):
        records.sort(key=lambda r:r["source_line_start"])
        for i,anchor in enumerate(records):
            if not ordinary(anchor) or "$" not in anchor["inline_annotations"]:
                continue
            w=records[i:i+6]
            n=anchor["locus_number"]
            reason=None
            if len(w)!=6:
                reason="page_edge"
            elif p=="f111r" and 14 in [r["locus_number"] for r in w]:
                reason="masked"
            elif [r["locus_number"] for r in w]!=list(range(n,n+6)):
                reason="coordinates"
            elif not all(ordinary(r) for r in w[1:]):
                reason="role"
            elif any("$" in r["inline_annotations"] for r in w[1:]) or any("%" in r["inline_annotations"] for r in w[2:]):
                reason="intervening_mark"
            if reason:
                losses[v][reason]+=1
                continue
            signs=tuple(initial(r) for r in w[2:])
            if None in signs:
                losses[v]["unclear_initial"]+=1
                continue
            views[v][p,n]=dict(group=anchor["folio_group"],page=p,anchor=n,signs=signs)
    views["common"]={k:e for k,e in views["ZL"].items() if e==views["IT"].get(k)}
    return views,{v:dict(c) for v,c in losses.items()}


def counts(events,absolute):
    table=[Counter(),Counter()]
    for r in events:
        offset=(r["anchor"]%2) if absolute else 0
        for j,c in enumerate(r["signs"][:2]):
            table[j^offset][c]+=1
    return table


def probability(table,a,b,offset,audit):
    x,y=table[offset],table[1-offset]
    if audit:
        ratio=Fraction(x[a]+1,y[a]+1)/Fraction(x[b]+1,y[b]+1)
        return float(ratio/(1+ratio))
    correct=(x[a]+1)*(y[b]+1)
    opposite=(y[a]+1)*(x[b]+1)
    return correct/(correct+opposite)


def analyze(panel,audit):
    events=list(panel.values())
    groups=sorted({r["group"] for r in events})
    by_group={}
    for g in groups:
        train=[r for r in events if r["group"]!=g]
        held=[r for r in events if r["group"]==g]
        tables=[counts(train,mode) for mode in (False,True)]
        scores=defaultdict(list)
        for r in held:
            for j,label in ((0,"early"),(2,"late")):
                a,b=r["signs"][j:j+2]
                for k,model in enumerate(("reset","page")):
                    prob=probability(tables[k],a,b,(r["anchor"]%2)*k,audit)
                    scores[label+"_"+model].append(log2(2*prob))
                    scores[label+"_"+model+"_accuracy"].append(1 if prob>.5 else 0 if prob<.5 else .5)
        by_group[g]={k:mean(s) for k,s in scores.items()}
        by_group[g]["late_reset_minus_page"]=by_group[g]["late_reset"]-by_group[g]["late_page"]
    support={str(p):dict(n=sum(r["anchor"]%2==p for r in events),
                         groups=len({r["group"] for r in events if r["anchor"]%2==p})) for p in (0,1)}
    adequate=len(events)>=40 and len(groups)>=8 and all(x["n"]>=8 and x["groups"]>=4 for x in support.values())
    summary={}
    if groups:
        keys=list(by_group[groups[0]])
        rng=Random(2356)
        samples=[rng.choices(groups,k=len(groups)) for _ in range(2000)]
        for k in keys:
            values=[by_group[g][k] for g in groups]
            draws=sorted(sum(by_group[h][k] for h in s)/len(s) for s in samples)
            omissions=[mean(values[:i]+values[i+1:]) for i in range(len(values))] if len(groups)>1 else []
            summary[k]=dict(mean=mean(values),interval=[draws[49],draws[1949]],
                            min_omission=min(omissions,default=None),max_omission=max(omissions,default=None))
    verdict="insufficient_support"
    if adequate:
        def positive(k,margin):
            t=summary[k]
            return t["mean"]>margin and t["interval"][0]>0 and t["min_omission"]>0
        contrast=summary["late_reset_minus_page"]
        if positive("late_reset",.03) and positive("late_reset_minus_page",.03):
            verdict="mark_reset_transfer"
        elif positive("late_page",.03) and contrast["mean"]<-.03 and contrast["interval"][1]<0 and contrast["max_omission"]<0:
            verdict="page_parity_transfer"
        elif positive("early_reset",.05) and max(summary[k]["interval"][1] for k in ("late_reset","late_page"))<.03:
            verdict="early_contrast_without_worthwhile_late_transfer"
        else:
            verdict="unresolved"
    return dict(n=len(events),groups=len(groups),anchor_parities=support,scores=summary,
                by_group=by_group,verdict=verdict)


def measure(rows,split,audit):
    views,losses=select(rows,split)
    return dict(summary={v:analyze(p,audit) for v,p in views.items()},eligibility=losses,
                ledger={v:list(p.values()) for v,p in views.items()})
