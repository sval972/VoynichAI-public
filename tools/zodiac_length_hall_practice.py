"""Length-histogram feasibility, with invented captions and public chart rules only."""
from collections import Counter
from itertools import combinations_with_replacement, product
from pathlib import Path
import json
from tools.zodiac_profile_sensitivity import options

KINDS=("literal","STA","GC","FSG","mixed relaxation")


def lengths(word,kind):
    if kind=="literal":return {len(word)}
    return {sum(p) for p in options(word,"AGREE",kind,False)}


def finite(panels):
    alphabet=sorted(set().union(*(s for p in panels for s in p)) or {1})
    assert all(type(k) is int and k>=1 for k in alphabet)
    return alphabet,[[sorted(row or alphabet) for row in p] for p in panels]


def assign(panel,slots):
    owner={}
    def augment(i,visited):
        for j,k in enumerate(slots):
            if k in panel[i] and j not in visited:
                visited.add(j)
                if j not in owner or augment(owner[j],visited):
                    owner[j]=i
                    return True
        return False
    if not all(augment(i,set()) for i in range(len(panel))):return None
    result=[next(j for j,u in owner.items() if u==i) for i in range(len(panel))]
    assert len(set(result))==len(panel) and all(slots[j] in row for j,row in zip(result,panel,strict=True))
    return result


def solve(panels,node_cap=100000):
    ks,panels=finite(panels)
    start=Counter()
    witness=Counter()
    for p in panels:
        start|=Counter(v[0] for v in p if len(v)==1)
        witness|=Counter(v[0] for v in p)
    def output(lo,hist,limited):
        slots=sorted(hist.elements())
        assignments=[assign(p,slots) for p in panels]
        assert all(x is not None for x in assignments)
        return dict(interval=[lo,len(slots)],slots=slots,assignments=assignments,limited=limited)
    lo=max(start.total(),max(map(len,panels)))
    if witness.total()==lo:return output(lo,witness,False)
    if len(ks)>14:return output(lo,witness,True)
    masks=[[sum(1<<ks.index(k) for k in row) for row in p] for p in panels]
    constraints=[]
    for subset in range(1,1<<len(ks)):
        need=max(sum((m&subset)==m for m in p) for p in masks)
        indices=[i for i in range(len(ks)) if subset&(1<<i)]
        if need:constraints.append((indices,need))
    used=0
    for size in range(lo,witness.total()):
        seen=set()
        def visit(h):
            nonlocal used
            if h in seen:return None
            seen.add(h);used+=1
            if used>node_cap:raise TimeoutError
            for indices,need in constraints:
                deficit=need-sum(h[i] for i in indices)
                if deficit<=0:continue
                if deficit>size-sum(h):return None
                for i in indices:
                    child=list(h);child[i]+=1
                    found=visit(tuple(child))
                    if found is not None:return found
                return None
            return Counter(dict(zip(ks,h,strict=True)))
        try:found=visit(tuple(start[k] for k in ks))
        except TimeoutError:return output(size,witness,True)
        if found is not None:return output(size,found,False)
    return output(witness.total(),witness,False)


def brute(panels):
    _,panels=finite(panels)
    opt=None
    for assignment in product(*(product(*panel) for panel in panels)):
        hist=Counter()
        for picked in assignment:hist|=Counter(picked)
        size=hist.total()
        opt=size if opt is None else min(opt,size)
    return opt


def main():
    choices=[set(),{1},{2},{3},{1,2},{1,3},{2,3},{1,2,3}]
    pairs=list(combinations_with_replacement(choices,2))
    tests=0
    for a,b in combinations_with_replacement(pairs,2):
        optimum=brute([a,b])
        assert solve([a,b])["interval"]==[optimum,optimum]
        tests+=1
    sizes=[5,6,8,9,11,13,18,22]
    panels=[["iin" if n==22 else "a"]*n for n in sizes]
    examples={}
    for kind in KINDS:
        examples[kind]=solve([[lengths(w,kind) for w in p] for p in panels])
    assert examples["literal"]["interval"]==[40,40] and examples["FSG"]["interval"]==[22,22]
    wild=solve([[set()]*n for n in sizes])
    assert wild["interval"]==[22,22]
    invariant={k:solve([[lengths("aa" if n==22 else "a",k)]*n for n in sizes]) for k in KINDS}
    interrupted=solve([[{1,2}]*22,[{2,3}]*18],node_cap=0)
    assert interrupted["limited"] and interrupted["interval"]==[22,40]
    out=Path("results/preparation/zodiac_length_hall_invented.json")
    with out.open("x",encoding="ascii") as f:
        json.dump(dict(tiny_exhaustive=tests,synthetic_chart_examples=examples,
                       wildcard=wild,other_chart_example=invariant,limited=interrupted),f,sort_keys=True)
    print(tests,{k:v["interval"] for k,v in examples.items()},
          {k:v["interval"] for k,v in invariant.items()})


if __name__=="__main__":main()
