"""Calibrated open-set recognition and exact near-verbatim recurrence census."""
from collections import Counter,defaultdict
from math import comb
import numpy as np
from src.statistics import unanchored_reading_code as reading
from src.statistics.page_edit_support import edit_distance


def retained(words,text):
    return len(words)>=4 and len(set(words))>=3 and len(text)>=20


def grams(text,q):
    return Counter(text[i:i+q] for i in range(len(text)-q+1))


class LineIndex:
    def __init__(self,lines,audit):
        self.audit=audit
        self.q=4 if audit else 3
        self.keys=sorted(lines)
        self.text=[lines[k] for k in self.keys]
        self.lengths=np.array(list(map(len,self.text)),dtype=int)
        postings=defaultdict(list)
        for i,t in enumerate(self.text):
            for gram,n in grams(t,self.q).items():
                postings[gram].append((i,n))
        self.post={g:np.array(rows,dtype=int).T for g,rows in postings.items()}

    def find(self,query):
        n=len(query)
        maximum=np.maximum(n,self.lengths)
        budget=(3*maximum)//20
        overlap=np.zeros(len(self.keys),dtype=int)
        for gram,count in grams(query,self.q).items():
            if gram in self.post:
                ids,counts=self.post[gram]
                overlap[ids]+=np.minimum(count,counts)
        # A single edit destroys at most q contiguous q-grams from either string.
        feasible=(np.abs(n-self.lengths)<=budget)&(maximum-self.q+1-overlap<=self.q*budget)
        distance=(lambda t:edit_distance(query,t)) if self.audit else reading.distance_fn(query)
        hits={}
        for i in np.flatnonzero(feasible):
            d=distance(self.text[i])
            if d<=budget[i]:
                hits[self.keys[i]]=int(d)
        return hits


def fold(books,folds,view,index,audit):
    fg,eva=books["FG_FSG"],books[view]
    aligned=defaultdict(Counter)
    for k in sorted(fg.keys()&eva.keys()):
        if folds[k[0]]!=index and len(fg[k])==len(eva[k]):
            for w,y in zip(fg[k],eva[k]):
                aligned[w][y]+=1
    mono,_=reading.candidates(aligned,audit)
    code={c:reading.best(v) for c,v in mono.items()}
    target={k:"".join(ws) for k,ws in eva.items() if folds[k[0]]==index and retained(ws,"".join(ws))}
    search=LineIndex(target,audit)
    rows=[]
    for k,ws in sorted(fg.items()):
        if folds[k[0]]!=index:
            continue
        query="".join(code.get(c,"?") for w in ws for c in w)
        if not retained(ws,query):
            continue
        hits=search.find(query)
        rows.append(dict(key=k,present=k in target,equal=len(ws)==len(eva[k]) if k in target else None,
                         true_hit=k in hits,unique_true=k in hits and len(hits)==1,
                         off_locus=any(h!=k for h in hits),off_group=any(h[0]!=k[0] for h in hits),
                         hits=[[h,d] for h,d in sorted(hits.items())]))
    return rows,dict(code=code,target_roster=sorted(target))


def rates(rows,selector,field,seed):
    groups=defaultdict(list)
    for r in rows:
        if selector(r):
            groups[r["key"][0]].append(r[field])
    if not groups:
        return dict(n=0,groups=0,rate=None)
    x=np.array([np.mean(rs) for rs in groups.values()])
    omits=[x.mean(),*((x.sum()-x)/(len(x)-1) if len(x)>1 else [])]
    boot=np.random.default_rng(seed).integers(len(x),size=(2000,len(x)))
    return dict(n=sum(map(len,groups.values())),hits=int(sum(sum(rs) for rs in groups.values())),groups=len(x),
                rate=float(x.mean()),omission=[float(min(omits)),float(max(omits))],
                interval=np.quantile(x[boot].mean(axis=1),[.025,.975]).tolist())


def calibration(rows,seed):
    out={}
    for j,(name,select,field) in enumerate([
        ("present",lambda r:r["present"],"true_hit"),("unique",lambda r:r["present"],"unique_true"),
        ("equal",lambda r:r["present"] and r["equal"],"true_hit"),("unequal",lambda r:r["present"] and not r["equal"],"true_hit"),
        ("remove_true",lambda r:True,"off_locus"),("other_group",lambda r:True,"off_group"),
        ("naturally_absent",lambda r:not r["present"],"off_locus")]):
        out[name]=rates(rows,select,field,seed+j)
    a,b=out["present"],out["remove_true"]
    good=(min(a["n"],b["n"])>=100 and min(a["groups"],b["groups"])>=8 and
          a["omission"][0]>.50 and a["interval"][0]>.40 and b["omission"][1]<.05 and b["interval"][1]<.08)
    return dict(decision="CALIBRATED" if good else "UNRESOLVED",panels=out)


def census(books,audit):
    common=set.intersection(*[set(rows) for rows in books.values()])
    eligible=sorted(k for k in common if all(retained(rows[k],"".join(rows[k])) for rows in books.values()))
    hits={}
    for view,rows in books.items():
        idx=LineIndex({k:"".join(rows[k]) for k in eligible},audit)
        pairs={}
        for k in eligible:
            for h,d in idx.find("".join(rows[k])).items():
                if k<h and k[0]!=h[0]:
                    pairs[k,h]=d
        hits[view]=pairs
    common_hits=set.intersection(*(set(pairs) for pairs in hits.values()))
    groups=Counter(k[0] for k in eligible)
    n=comb(len(eligible),2)-sum(comb(count,2) for count in groups.values())
    return dict(eligible=eligible,possible_pairs=n,groups=len(groups),
                hits={v:[[a,b,d] for (a,b),d in sorted(pairs.items())] for v,pairs in hits.items()},
                unanimous=[[a,b,{v:hits[v][a,b] for v in hits}] for a,b in sorted(common_hits)])
