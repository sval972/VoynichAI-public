"""Only unordered cohorts, physical geometry and allocated addresses leave preflight."""
from collections import Counter,defaultdict
from pathlib import Path
import json
from tools.narrow_development_census import shapes
from tools.narrow_space_projection import plan,project
from tools.soft_space_opportunity import admission,connection,lock,read

DEST=Path("results/E2402")
PRIOR=Path("results/preparation/narrow_development_opportunity.json")
VIEWS=("literal","STA")

def snapshot(db):
    db.execute("BEGIN")
    db.create_function("narrow_plan",5,plan)
    roster,_=admission(db,True,False,True)
    assert lock(roster)==read(PRIOR)["addresses_sha256"]
    return roster

def allocate(rows,prior):
    assert lock(rows)==prior["commitment"]
    by=defaultdict(lambda:defaultdict(Counter))
    for addr,key,shape,s,r in rows:
        if len(shape)>1:by[key][s][r]+=1
    sheets=sorted({s for bank in by.values() for s in bank},key=lambda s:lock(["narrow-roles-20261203",s]))
    fit=set(sheets[::2]);held=set(sheets[1::2])
    assert len(fit)==len(held)==22 and lock(sheets)==prior["geometry"]["split_digest"]
    allowed=defaultdict(set);counts={}
    for key,bank in by.items():
        a,b=(sum((v for s,v in bank.items() if s in part),Counter()) for part in (fit,held))
        if not all(a[r] and b[r] for r in (0,1)):continue
        counts[key]=a
        for r in (0,1):
            if 2*(a[r]//2+1)<a.total():
                for s in held & bank.keys():
                    if bank[s][r]:allowed[s,r].add(key)
    owner={}
    def reserve(s,seen):
        for key in sorted((allowed[s,0]|allowed[s,1])-seen):
            seen.add(key)
            if key not in owner or reserve(owner[key],seen):
                owner[key]=s
                return True
        return False
    for s in sorted(held):assert reserve(s,set())
    panel=[]
    for key,s in sorted(owner.items()):
        addr,r=min(((addr,r) for addr,b,_,t,r in rows if b==key and t==s and key in allowed[s,r]),
                   key=lambda ar:lock(["narrow-held",ar[0]]))
        panel.append((key,s,addr,r,counts[key][r],counts[key][1-r]))
    assert lock(panel)==prior["geometry"]["fit_even"]["panel_commitment"]
    return dict(panel=panel,training=[(key,s,addr,r) for addr,key,shape,s,r in rows if key in owner and s in fit])

def blinded_frame():
    bags=defaultdict(list)
    with connection() as db:
        for g,split,page,locus,sheet,_,_,protected,sources in snapshot(db):
            out,twins=project(db,g,split,page,locus,protected,sources)
            for i,j in sorted(twins.items()):
                role=int(2*i>=len(out[0]))
                if role!=int(2*j>=len(out[1])):continue
                other=shapes("ZL",out[1][j])
                for panel,key,size in shapes("IT",out[0][i]):
                    if (panel,key,size) in other:bags[panel].append(((locus,i),key,size,sheet,role))
    prior=read(PRIOR)["bags"]
    return {p:allocate(bags[p],prior["agreed/"+p]) for p in VIEWS}

def exposure(frame):
    def sets(view):
        f=frame[view]
        return ({tuple(row[2]) for row in f["training"]},{tuple(row[2]) for row in f["panel"]},
                {row[1] for row in f["training"]},{row[1] for row in f["panel"]})
    a,b=map(sets,VIEWS)
    assert not (a[0]|b[0])&(a[1]|b[1]) and not (a[2]|b[2])&(a[3]|b[3])
    return {k:[len(x),len(y),len(x&y)] for k,x,y in zip(
        ("fit_occurrences","held_occurrences","fit_sheets_used","held_sheets"),a,b)}

if __name__=="__main__":
    frame=blinded_frame()
    DEST.mkdir(exist_ok=True)
    with (DEST/"allocation.json").open("x") as f:json.dump(frame,f,separators=(",",":"))
    print("Allocation verified",exposure(frame))
