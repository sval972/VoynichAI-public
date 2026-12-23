"""Length-only balanced interventions. Never imports corpus readers."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

def load(p):
    return json.loads(Path(p).read_bytes())

def priority(x):
    return sha256(json.dumps(x,separators=(',',':')).encode()).digest()

def frame():
    panels=load('results/E2392/boundary_ambiguity.json')['lines']['raw']
    roster=load('results/E2392/frame.json')['lines']
    sheets={p:(q,s) for q,s,_,p,_ in load('results/E2389/frame.json')['pages']}
    bins=defaultdict(lambda:[[],[]])
    total=Counter()
    for locus,r in sorted(panels.items()):
        n=1+max(r['always']+r['optional']+r['never'],default=0)
        edges=[0,*roster[locus]['raw']['IT'],n]
        lengths=[b-a for a,b in zip(edges,edges[1:])]
        sheet=sheets[locus.split('/')[0]]
        for i,width in enumerate(lengths):
            bins[sheet,width][0].append((locus,i,1))
            total['words']+=1
            if i+1<len(lengths):
                bins[sheet,width+lengths[i+1]][1].append((locus,i,2))
                total['spaces']+=1
    # Scarcer width/arm first, stable address hash, no lexical screening.
    selected=defaultdict(list)
    used=set()
    def slots(r):
        return {(r[0],i) for i in range(r[1],r[1]+r[2])}
    for (sheet,w),arms in sorted(bins.items(),key=lambda x:(min(map(len,x[1])),x[0])):
        if not all(arms):continue
        singles,joins=[sorted(rows,key=priority) for rows in arms]
        for j in joins:
            if used & slots(j):continue
            a=next((a for a in singles if not slots(a)&(used|slots(j))),None)
            if a:
                selected[sheet].append((w,a,j))
                used.update(slots(a)|slots(j))
    assert len(used)==3*sum(map(len,selected.values()))
    return selected,total

if __name__=='__main__':
    selected,total=frame()
    print(total,len(selected),sum(map(len,selected.values())),sorted(map(len,selected.values())))
