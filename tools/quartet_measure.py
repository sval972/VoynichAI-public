"""E2396 producer. The pure functions accept synthetic records without releasing a source."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import re

PAIRS=(((0,1),(2,3)),((0,2),(1,3)),((0,3),(1,2)))
FEATURES=("suffix","prefix","whole")

def disposition(r):
    if r["locus_id"]=="f111r.14":return "masked"
    if r["locus_type"] not in {"P0","P1"}:return "role"
    if r["invalid_locus"] or r["locator"] not in ("@","+","*"):return "locator"
    if r["alphabet"] not in ("Eva-","EvaT"):return "alphabet"
    if "linked_fragment" in r["line_analysis_exclusions"]:return "linked"
    if {"drawing_interruption","truncated"}.intersection(r["flags"]):return "interrupted"
    if any(c not in ("%","$") and not re.fullmatch(r"@[A-Z]=.",c) for c in r["inline_annotations"]):return "annotation"
    words=r["segments"]
    if not words or not re.fullmatch(r"[abcdefghijklmnopqrstuvxyz]{3,}",words[-1]):return "unknown_or_short"
    if r["boundaries"] and r["boundaries"][-1]!="certain":return "uncertain_cut"
    return "usable"

def windows(rows):
    ledgers={v:{} for v in ("IT","ZL")}
    barriers=defaultdict(Counter)
    for (view,g,page),block in sorted(rows.items()):
        seq=[]
        for r in sorted(block,key=lambda x:x["source_line_start"]):
            reason=disposition(r)
            barriers[view][reason]+=1
            if reason!="usable":
                seq.clear()
                continue
            n=r["locus_number"]
            if "%" in r["inline_annotations"] or seq and seq[-1][0]+1!=n:seq.clear()
            seq.append((n,r["locus_id"],r["segments"][-1]))
            if len(seq)>=4:
                key=(g,page,tuple(x[1] for x in seq[-4:]))
                assert key not in ledgers[view]
                ledgers[view][key]=tuple(x[2] for x in seq[-4:])
            if "$" in r["inline_annotations"]:seq.clear()
    common=ledgers["IT"].keys() & ledgers["ZL"].keys()
    ledgers["AGREE"]={k:ledgers["IT"][k] for k in common if ledgers["IT"][k]==ledgers["ZL"][k]}
    return ledgers,dict(barriers),len(common)

def tally(words):
    vals=[]
    for f in FEATURES:
        def match(i,j):
            a,b=words[i],words[j]
            if f=="whole":return a==b
            return a!=b and min(len(a),len(b))>=2 and (a[-2:]==b[-2:] if f=="suffix" else a[:2]==b[:2])
        vals.extend(sum(match(i,j) for i,j in pairs) for pairs in PAIRS)
    return [1,*vals,max(vals[:3])-vals[1]]

def assessment(groups):
    n=sum(v[0] for v in groups.values())
    if not n:return dict(groups=0,windows=0,support=False,rates=[],margins=[],passes=False)
    rates=[sum(Fraction(v[i],2*v[0]) for v in groups.values())/len(groups) for i in range(1,11)]
    sa=rates[1]-max(rates[0],rates[2])
    pa=rates[4]-max(rates[3],rates[5])
    adj=rates[0]-max(rates[1:3])
    pre=rates[3]-max(rates[4:6])
    support=n>=100 and len(groups)>=12
    return dict(groups=len(groups),windows=n,support=support,rates=list(map(str,rates)),
                margins=list(map(str,(sa,sa-pa,adj,adj-pre))),
                passes=support and sa>=Fraction(3,100) and sa-pa>=Fraction(2,100))

def decisions(groups,sheets):
    cuts={"all":set()}
    for g in groups:cuts["group/"+g]={g}
    for sh in set(sheets[g] for g in groups):cuts["sheet/"+sh]={g for g in groups if sheets[g]==sh}
    scores={c:assessment({g:v for g,v in groups.items() if g not in drop}) for c,drop in sorted(cuts.items())}
    intervals=[]
    for i in range(2):
        m=[Fraction(v["margins"][i]) for v in scores.values() if v["margins"]]
        intervals.append([str(min(m)),str(max(m))] if m else [])
    return dict(totals=groups,scores=scores,intervals=intervals)

def analyze(ledgers,sheets):
    out={}
    for view,windows_ in ledgers.items():
        groups={}
        for (g,_,_),words in windows_.items():
            sums=groups.setdefault(g,[0]*11)
            for i,n in enumerate(tally(words)):sums[i]+=n
        out[view]=decisions(groups,sheets)
    scores=[s for p in out.values() for s in p["scores"].values()]
    decision="insufficient_support" if any(not s["support"] for s in scores) else "written_alternation" if all(s["passes"] for s in scores) else "margins_failed"
    return out,decision
