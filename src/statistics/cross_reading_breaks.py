"""Predict documented breaks using the preceding word count and following initial."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import log2
from random import Random
from statistics import mean, median
import re

from src.corpus import ivtff
from src.statistics.fsg_dictionary import normalize
from src.statistics.marked_line_parity import initial
from src.statistics.marked_opener_returns import ordinary


def tags_ok(tags):
    return all(c in ("%","$") or re.fullmatch(r"@[A-Z]=.",c) for c in tags)


def extract(ledger,rows,split,audit):
    eva={v:{} for v in ("ZL","IT")}
    for r in rows:
        g,p,n,v=r["folio_group"],r["page"],r["locus_number"],r["source_id"]
        assert v in eva and split[g]["split"]==r["split"]=="train" and p in split[g]["pages"]
        if g in ("f1","f116") or r["locus_id"]=="f111r.14" or not ordinary(r):
            continue
        if r["alphabet"] not in ("Eva-","EvaT") or not tags_ok(r["inline_annotations"]):
            continue
        if {"drawing_interruption","truncated"} & set(r["flags"]):
            continue
        # A spelling can be ambiguous even when every word division is definite.
        width=(len(r["segments"]) if all(r["segments"]) and all(b=="certain" for b in r["boundaries"]) else None)
        key=g,p,n
        assert key not in eva[v]
        eva[v][key]=(width,initial(r),"$" in r["inline_annotations"],r["source_line_start"],r["source_line_end"])
    def joins(book):
        out={}
        for (g,p,n),(width,_,mark,_,end) in book.items():
            right=book.get((g,p,n+1))
            if right and right[3]==end+1 and width and right[1]:
                out[g,p,n]=(width,right[1],mark)
        return out
    left,right=joins(eva["ZL"]),joins(eva["IT"])
    target={k for k in left.keys() & right.keys() if left[k][2]==right[k][2]}
    wanted=target|{(g,p,n+1) for g,p,n in target}
    fsg={}
    for r in ledger:
        g=r["group"]
        p,loc=r["key"]
        assert split[g]["split"]=="train" and p in split[g]["pages"]
        if g in ("f1","f116") or loc=="f111r.14" or r["kind"] not in ("P0","P1"):
            continue
        n=int(loc.rsplit(".",1)[1])
        if (g,p,n) not in wanted or r["disposition"] not in ("ACCEPT","OUTSIDE_3_TO_64"):
            continue
        if "linked_fragment" in r["source_exclusions"]:
            continue
        raw=r["raw_source_lines"]
        assert sha256(raw.encode()).hexdigest()==r["raw_lines_sha256"]
        logical=list(ivtff.logical_lines(raw))
        assert len(logical)==1
        m=ivtff.LOCUS.fullmatch(logical[0][-1])
        assert m and (m["page"],int(m["number"]),m["kind"])==(p,n,r["kind"])
        tags=ivtff.INLINE.findall(m["text"])
        if m["locator"] not in ("@","+","*") or not tags_ok(tags):
            continue
        ws=normalize(m["text"].strip(),audit)
        assert ws
        if r["disposition"]=="ACCEPT":
            assert ws[1:]==r["words"] and 3<=len(ws)<=64
        elif len(ws)>2:
            continue
        assert (g,p,n) not in fsg
        fsg[g,p,n]=len(ws),ws[0][0],"$" in tags,*r["source_lines"]
    third=joins(fsg)
    common=target & third.keys()
    books={"ZL":{},"IT":{},"FSG":{}}
    for k in sorted(common):
        for v,b in (("ZL",left),("IT",right),("FSG",third)):
            books[v][k]=dict(width=b[k][0],sign=b[k][1],mark=left[k][2])
    agreement=Counter(f"{int(left[k][2])}_{int(third[k][2])}" for k in common)
    return books,dict(eva_features={v:len(b) for v,b in (("ZL",left),("IT",right))},
                      eva_discordant=sum(left[k][2]!=right[k][2] for k in left.keys() & right.keys()),
                      agreed_eva=len(target),fsg_overlap=len(common),eva_fsg_marks=dict(agreement))


def prepare(book):
    pages=defaultdict(list)
    for k in sorted(book):
        pages[k[:2]].append(k)
    out=[]
    for keys in pages.values():
        center=median(book[k]["width"] for k in keys)
        for i,k in enumerate(keys):
            r=book[k]
            size=sum(r["width"]/center>=t for t in (.50,.75,.90,1.10))
            other=keys[(i+len(keys)//2)%len(keys)]
            out.append(dict(key=list(k),width=size,raw_width=r["width"],sign=r["sign"],shifted=book[other]["sign"],
                            mark=r["mark"]))
    return out


def forecasts(train,held,audit):
    total=len(train)
    hits=sum(r["mark"] for r in train)
    base=Fraction(hits+1,total+2)
    tallies={k:defaultdict(Counter) for k in ("width","sign","shifted")}
    for r in train:
        for k,table in tallies.items():
            table[r[k]][r["mark"]]+=1
    def conditional(k,value):
        counts=tallies[k][value]
        return (counts[True]+8*base)/(sum(counts.values())+8)
    def combined(a,b):
        if audit:
            pos=a*b/base
            neg=(1-a)*(1-b)/(1-base)
            return pos/(pos+neg)
        odds=(a/(1-a))*(b/(1-b))*(1-base)/base
        return odds/(1+odds)
    for r in held:
        w,s,t=[conditional(k,r[k]) for k in ("width","sign","shifted")]
        yield r,dict(flat=base,width=w,initial=s,joint=combined(w,s),displaced=combined(w,t))


def confusion_label(actual, predicted):
    return ("true_" if actual == predicted else "false_")+("positive" if predicted else "negative")


def assess(book,audit):
    data=prepare(book)
    groups=sorted({r["key"][0] for r in data})
    scores={}
    calls=defaultdict(Counter)
    predictions=[]
    for g in groups:
        losses=defaultdict(list)
        for r,ps in forecasts([r for r in data if r["key"][0]!=g],[r for r in data if r["key"][0]==g],audit):
            predictions.append(dict(**r,probabilities={k:float(p) for k,p in ps.items()}))
            for k,p in ps.items():
                losses[k].append(-log2(float(p if r["mark"] else 1-p)))
                calls[k][confusion_label(r["mark"],p>=Fraction(1,2))]+=1
        scores[g]={k:mean(l) for k,l in losses.items()}
    marks=sum(r["mark"] for r in data)
    marking_groups=len({r["key"][0] for r in data if r["mark"]})
    eligible=marks>=25 and len(data)-marks>=40 and marking_groups>=8
    metrics={}
    if groups:
        rng=Random(2358)
        samples=[rng.choices(groups,k=len(groups)) for _ in range(2000)]
        for k in ("flat","width","initial","displaced"):
            diff={g:scores[g][k]-scores[g]["joint"] for g in groups}
            draws=sorted(sum(diff[g] for g in s)/len(s) for s in samples)
            omissions=[mean(diff[h] for h in groups if h!=g) for g in groups] if len(groups)>1 else []
            lo=min(omissions,default=None)
            metrics[k]=dict(gain=mean(diff.values()),interval=[draws[49],draws[1949]],min_omission=lo,
                            positive=bool(eligible and mean(diff.values())>.015 and draws[49]>0 and lo is not None and lo>0))
    cases=calls["joint"]
    called=cases["true_positive"]+cases["false_positive"]
    precision=cases["true_positive"]/called if called else None
    recall=cases["true_positive"]/marks if marks else None
    return dict(n=len(data),groups=len(groups),marked=marks,marking_groups=marking_groups,eligible=eligible,
                precision=precision,recall=recall,positive=bool(eligible and precision is not None and precision>=.65 and recall>=.65 and
                all(metrics[k]["positive"] for k in ("width","initial","displaced"))),
                scores=metrics,confusion={k:dict(v) for k,v in calls.items()},by_group=scores),predictions


def measure(ledger,rows,split,audit):
    books,eligibility=extract(ledger,rows,split,audit)
    summary={}
    predictions={}
    for v,b in books.items():
        summary[v],predictions[v]=assess(b,audit)
    return dict(summary=summary,eligibility=eligibility,predictions=predictions)
