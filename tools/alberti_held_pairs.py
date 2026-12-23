"""Exact completion of a partially observed cipher wheel, including its unknown labelling."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import combinations,permutations
import json,random
from tools.indicator_state_layout import OUT
from tools.margin_disk_feasibility import latin,OUTER,TAGS,pilot,ROOT

def placements(observed,n):
    states=sorted(observed)
    first=states[0]
    # Canonical placement changes the wheel origin only.
    def extend(shifts,wheel):
        if len(shifts)==len(states):
            yield shifts,wheel
            return
        remaining=[s for s in states if s not in shifts]
        def choices(s):
            for d in range(n):
                if d in shifts.values():continue
                added={(p+d)%n:c for p,c in observed[s].items()}
                if any(k in wheel and wheel[k]!=c for k,c in added.items()):continue
                union=wheel|added
                if len(set(union.values()))==len(union):yield d,union
        options=[(s,list(choices(s))) for s in remaining]
        s,valid=min(options,key=lambda row:(len(row[1]),row[0]))
        for d,union in valid:yield from extend(shifts|{s:d},union)
    yield from extend({first:0},dict(observed[first]))

def possible(key,query,n):
    shifts,wheel=key
    i=(shifts[query[0]]+query[1])%n
    return {wheel[i]} if i in wheel else set(range(n))-set(wheel.values())

def complete(key,query,value,n):
    shifts,w=key
    i=(shifts[query[0]]+query[1])%n
    w=w|{i:value}
    rest=iter(sorted(set(range(n))-set(w.values())))
    return dict(shifts=shifts,ring=[w[j] if j in w else next(rest) for j in range(n)])

def fixture():
    for n in (3,4):
        true=list(reversed(range(n)))
        fit={0:{0:true[0]},1:{1:true[2]}}
        ps=list(placements(fit,n))
        for query in [(s,x) for s in fit for x in range(n)]:
            brute={r[(s*query[0]+query[1])%n] for r in permutations(range(n)) for s in range(1,n)
                if all(r[(s*a+b)%n]==c for a,v in fit.items() for b,c in v.items())}
            assert set.union(*(possible(p,query,n) for p in ps))==brute

def sample(words,c):
    return [(tag,OUTER.index(x)) for j,tag in enumerate(TAGS) if tag is not None
            for x in "".join(words[c*63+j*3:c*63+j*3+3])]

def nondisk(keys):
    # Rotations on a common labelled wheel commute relative to any reference key.
    n=len(keys[0]);base=keys[0]
    rel=[[key[base.index(i)] for i in range(n)] for key in keys]
    return any(a[b[i]]!=b[a[i]] for a,b in combinations(rel,2) for i in range(n))

def alter(keys,fit,queries):
    for s,p in sorted(queries):
        if p in fit[s]:continue
        for q in range(20):
            if q==p or q in fit[s]:continue
            alt=[r.copy() for r in keys]
            alt[s][p],alt[s][q]=alt[s][q],alt[s][p]
            if nondisk(alt):
                assert all(alt[t][a]==y for t,v in fit.items() for a,y in v.items())
                return alt,(s,p,q)
    return None,None

def run():
    fixture()
    hashes=["359efbd7f0abd541525807aacb2be608e72c7f7f5fab1ce2f4b38acfd342d72c","ecac4fef9d510f0d82bc6bf4508f1f92f35d77c244ca48e9acdecf8bc4ffd11c","6bef8f37cb47e707225d6ef69c93efd6ff7d2688c83e47176aaace5b051923b5"]
    assert sha256((ROOT/"tools/margin_disk_feasibility.py").read_bytes()).hexdigest()=="984149b0fec5641b29768d11ce68c2f1266eece84f946b1e6f5096f9cc178366"
    books={}
    for book,h in zip(("GEN","EXO","LEV"),hashes,strict=True):
        assert sha256((ROOT/f"results/E055/v1/Latin_{book}_tokens.jsonl.gz").read_bytes()).hexdigest()==h
        books[book]=latin(book)
        assert sum(row["qualifies"] for row in pilot(books[book])["one_disk"])==32
    results=[];examples={}
    for case in range(32):
        shifts=random.Random(237700+case).sample(range(24),8)
        keys=[[(i+d)%24 for i in range(24)] for d in shifts]
        fit={i:{} for i in range(8)}
        for s,x in sample(books["GEN"],case):fit[s][x]=keys[s][x]
        valid=list(placements(fit,24))
        assert valid
        for book in ("EXO","LEV"):
            obs=Counter(sample(books[book],case))
            alt,swap=alter(keys,fit,obs)
            modes={"disk":keys}
            if alt:modes["altered"]=alt
            grades=defaultdict(Counter)
            for (s,x),count in sorted(obs.items()):
                q=s,x
                ds=set.union(*(possible(k,q,24) for k in valid))
                free={fit[s][x]} if x in fit[s] else set(range(24))-set(fit[s].values())
                assert ds<=free and keys[s][x] in ds
                if len(free)>1 and "independent" not in examples:
                    witnesses=[]
                    for value in sorted(free)[:2]:
                        tables=[]
                        for t,known in fit.items():
                            assigned=known|({x:value} if t==s else {})
                            rest=iter(sorted(set(range(24))-set(assigned.values())))
                            tables.append([assigned[i] if i in assigned else next(rest) for i in range(24)])
                        assert all(len(set(row))==24 for row in tables)
                        assert all(tables[t][u]==y for t,v in fit.items() for u,y in v.items())
                        assert tables[s][x]==value
                        witnesses.append(tables)
                    examples["independent"]=dict(case=case,book=book,pair=q,labels=sorted(free)[:2],permutations=witnesses)
                if len(ds)>1 and "ambiguous" not in examples:
                    ks=[]
                    for value in sorted(ds)[:2]:
                        key=complete(next(k for k in valid if value in possible(k,q,24)),q,value,24)
                        assert key["ring"][(key["shifts"][s]+x)%24]==value
                        assert all(key["ring"][(key["shifts"][t]+u)%24]==y for t,v in fit.items() for u,y in v.items())
                        ks.append(key)
                    examples["ambiguous"]=dict(case=case,book=book,pair=q,keys=ks)
                group="seen" if x in fit[s] else "unseen"
                for mode,k in modes.items():
                    for model,offered in (("disk",ds),("independent",free)):
                        status="undetermined" if len(offered)>1 else "correct" if k[s][x] in offered else "wrong"
                        grades["/".join((mode,model,group,"distinct"))][status]+=1
                        grades["/".join((mode,model,group,"occurrence"))][status]+=count
            results.append(dict(book=book,case=case,alignments=len(valid),swap=swap,grades=grades))
    out=dict(results=results,examples=examples)
    (OUT/"held_pairs.json").write_text(json.dumps(out,indent=1)+"\n")
    for book in ("EXO","LEV"):
        sums=defaultdict(Counter)
        for r in results:
            if r["book"]==book:
                for k,v in r["grades"].items():sums[k].update(v)
        print(book,dict(sums))
    print("ambiguous example",list(examples),"alignments",Counter(r["alignments"] for r in results))
if __name__=="__main__":run()
