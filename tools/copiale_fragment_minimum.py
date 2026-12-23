"""Supplemental exact decision search. Replay branch exhaustion; a cap never proves a bound."""
from itertools import combinations
from time import monotonic
from pathlib import Path
import json
from tools.copiale_fragment_collision import get_rows, group, SOURCE, DEST, serialize


def simplify(constraints):
    keep=[]
    for mask in sorted(set(constraints),key=lambda m:(m.bit_count(),m)):
        if not any(s & mask == s for s in keep):
            keep.append(mask)
    return tuple(keep)


def solve(masks, budget, stop, log):
    log[0]+=1
    if monotonic()>stop: raise TimeoutError
    if not masks:return ()
    used=0
    bound=0
    for m in masks:
        if not used & m:
            used|=m
            bound+=1
    if bound>budget:return None
    # Branch on every permissible line of one still-unseparated pair.
    bits=[]
    m=masks[0]
    while m:
        b=m&-m
        bits.append(b)
        m-=b
    residuals = sorted(((tuple(z for z in masks if not z & b), b) for b in bits),
                       key=lambda item: (len(item[0]), item[1]))
    tried = []
    for remainder,b in residuals:
        # An earlier choice of one line left a subset of these constraints.
        # If that easier child already failed, its superset must fail as well.
        left = set(remainder)
        if any(old <= left for old in tried):
            continue
        tried.append(left)
        tail=solve(remainder,budget-1,stop,log)
        if tail is not None:return (b.bit_length()-1,*tail)
    return None


def main():
    d=json.loads(SOURCE.read_bytes())
    rows,_=get_rows()
    out={}
    for h in ('0','1'):
        ids=d['panels'][h+'/all/0']['rows']
        full=group(rows,ids,d['inventory'])
        masks=simplify(sum(1<<i for i,(x,y) in enumerate(zip(a,b)) if x!=y) for a,b in combinations(full,2))
        lb=d['proof'][h]['lower']
        upper=d['proof'][h]['cover_global_rows']
        attempts=[]
        stop=monotonic()+24
        for k in range(lb,len(upper)):
            nodes=[0]
            try:
                result=solve(masks,k,stop,nodes)
            except TimeoutError:
                attempts.append([k,'cap',nodes[0]])
                break
            if result is None:
                lb=k+1
                attempts.append([k,'exhausted',nodes[0]])
            else:
                upper=[ids[j] for j in result]
                assert {tuple(r) for r in group(rows,upper,d['inventory']).values()}=={tuple(r) for r in full.values()}
                attempts.append([k,'cover',nodes[0]])
                break
        out[h]=dict(lower=lb,upper=len(upper),rows=upper,minimal_constraints=len(masks),attempts=attempts)
    print(out)
    (DEST/'20261203_copiale_minimum.json').write_bytes(serialize(out))

if __name__=='__main__':main()
