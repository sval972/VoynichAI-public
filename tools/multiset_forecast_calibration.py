"""Shared physical binary draws on anonymous geometry, with no manuscript order input."""
from collections import Counter,defaultdict
from math import comb
from pathlib import Path
import json,random

def geometry(frame):
    # Strip addresses, sheets and opaque bag identities at this interface.
    sites={};sheets={};groups={};layout={}
    for p,f in sorted(frame.items()):
        for key,s,addr,r,*rest in f["training"]+f["panel"]:
            site=sites.setdefault(tuple(addr),len(sites))
            sh=sheets.setdefault(s,len(sheets))
            bag=groups.setdefault((p,key),len(groups))
            if site in layout:assert layout[site][:2]==(sh,r)
            else:layout[site]=(sh,r,[])
            layout[site][2].append(bag)
    # An artificial order class is shared at an overlapping physical site.
    # Link the artificial switching regime across corresponding synthetic bags.
    parent=list(range(len(groups)))
    def root(i):
        while parent[i]!=i:i=parent[i]
        return i
    for _,_,keys in layout.values():
        for k in keys[1:]:parent[root(k)]=root(keys[0])
    views={}
    for p,f in frame.items():
        train=defaultdict(list)
        for k,s,a,r in f["training"]:train[k,r].append(sites[tuple(a)])
        views[p]=[[sites[tuple(a)],train[k,r],train[k,1-r]] for k,s,a,r,m,n in f["panel"]]
    return dict(sites=[[s,r,root(ks[0])] for _,(s,r,ks) in sorted(layout.items())],views=views)

def calibrate(g,nsim=2000):
    rng=random.Random(24022026);n=len(g["sites"])
    groups=sorted({k for _,_,k in g["sites"]})
    sheets=sorted({s for s,_,_ in g["sites"]})
    out={}
    for arm,switch,hi,lo in (("invariant",0,0,0),("iid-fair",1,.5,.5),("iid-skew",1,.3,.3),
                              ("sheet-null",1,0,0),("mixed-moderate",.5,.65,.3),
                              ("mixed-strong",.5,.85,.1),("all-switch-strong",1,.85,.1)):
        counts=Counter()
        for _ in range(nsim):
            states={k:(rng.random()<switch,rng.randrange(2)) for k in groups}
            page={s:rng.choice((.10,.90)) for s in sheets}
            truth=[0]*n
            for i,(s,r,k) in enumerate(g["sites"]):
                active,direction=states[k]
                prob=page[s] if arm=="sheet-null" else (hi if r==direction else lo) if active else 0.
                truth[i]=int(rng.random()<prob)
            passed=[]
            for view,rows in g["views"].items():
                up=down=small=0
                for target,same,other in rows:
                    a=sum(truth[i] for i in same);b=a+sum(truth[i] for i in other)
                    m=len(same);t=m+len(other);y=truth[target]
                    role=None if 2*a==m else int(2*a>m)
                    pool=None if 2*b==t else int(2*b>t)
                    up+=role==y and pool!=y
                    down+=pool==y and role!=y
                    small+=role==y and pool==1-y and 0<b<t
                d=up+down
                success=small>0 and 20*sum(comb(d,i) for i in range(up,d+1))<=2**d
                counts[view]+=success
                counts[view+"_wins"]+=up;counts[view+"_losses"]+=down
                passed.append(success)
            counts["joint"]+=all(passed)
        out[arm]=dict(counts)
    return dict(replicates=nsim,arms=out)

if __name__=="__main__":
    base=Path("results/E2402")
    g=geometry(json.loads((base/"allocation.json").read_bytes()))
    # The local calibration input keeps numeric incidence only. Packet includes
    # the results; its isolated executable rehearsal uses an invented geometry.
    results=calibrate(g)
    (base/"calibration.json").write_text(json.dumps(results,indent=2)+"\n")
    print(results)
