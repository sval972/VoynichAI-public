"""Independent arithmetic checks on the two historical comparisons and sparse books."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path
from statistics import median

from tools.psautier_room_inventory import INPUT, ID, clean_xml, inventory

D = Path("results/feasibility")
def read(path):
    return json.loads(path.read_bytes())

def psalter():
    expected=read(D/"psautier_final_role.json")["held"]
    docs=[doc for doc in clean_xml(INPUT).iter("TEI") if doc.find(".//body") is not None]
    data=[]
    for doc in docs:
        body=doc.find(".//body")
        marks=[e.get("n","") for e in body.iter("milestone") if e.get("unit")=="vers"]
        complete={a for a,b in zip(marks,marks[1:]) if a.startswith("101:") and
                  a[4:].isdigit() and b==f"101:{int(a[4:])+1}" and marks.count(a)==1}
        zones={z.get(ID):z for z in doc.iter("zone") if z.get("type")=="line"}
        phys=list(body.iter("lb"))
        current=None
        refs=defaultdict(list)
        elems={}
        for e in body.iter():
            if e.tag=="lb":
                current=e.get(ID)
            elif e.tag=="w":
                ref=e.get("facs","").lstrip("#")
                refs[current].append(ref)
                elems[ref]=e
        ok={}
        for lb in phys[:-1]:
            lid=lb.get(ID)
            z=zones.get(lb.get("facs","").lstrip("#"))
            if z is not None and refs[lid]==[c.get(ID) for c in z if c.get("type")=="word"]:
                ok[lid]=refs[lid]
        result={}
        for verse,rows in inventory(doc)[0].items():
            if verse not in complete or any(r[3] for r in rows):
                continue
            values=tuple(r[1] for r in rows)
            for k,(lid,_,boxed,_,idx) in enumerate(rows[:-1]):
                if not boxed or lid not in ok or idx>=len(ok[lid]):
                    continue
                end=idx==len(ok[lid])-1
                if not end and idx==0:
                    continue
                w=elems[ok[lid][idx]]
                if len(w.findall(".//choice"))!=len(w.findall(".//choice/abbr")) or len(w.findall(".//abbr"))!=len(w.findall(".//choice/expan")):
                    continue
                result[(int(verse[4:]),k,values)]=(end,int(w.find(".//abbr") is not None))
        data.append(result)
    counts=Counter()
    pair_effects=[]
    for i,j in combinations([i for i in range(len(data)) if i%4],2):
        by_side=defaultdict(list)
        paircounts=Counter()
        for key in data[i].keys() & data[j].keys():
            if key[0]%2:
                continue
            (a,x),(b,y)=data[i][key],data[j][key]
            if a!=b:
                first,last=(x,y) if a else (y,x)
                paircounts[f"{first}{last}"]+=1
                by_side[a].append(first-last)
        if len(by_side)==2:
            counts.update(paircounts)
            pair_effects.append(sum(Fraction(sum(v),2*len(v)) for v in by_side.values()))
    assert counts==expected["counts"] and len(pair_effects)==expected["pairs"]
    assert abs(float(sum(pair_effects)/len(pair_effects))-expected["delta"])<1e-15

def generator():
    result=read(D/"local_budget_proxy.json")["runs"]
    for label,v in result.items():
        variant,seed=label.split("_",1) if label.startswith("BASE") else label.rsplit("_",1)
        path=(Path(f"results/E041/v1/traced{seed}") if variant=="BASE" else
              Path("tmp/local-budget-replay")/label)/"trace.tsv"
        rows=[s.split("\t") for s in path.read_text().splitlines()]
        budget={int(r[1]):int(r[2]) for r in rows if r[0]=="L"}
        nonfinal={int(r[1]) for r in rows if r[0]=="L" and r[4]=="false"}
        width={int(r[1]):int(r[3]) for r in rows if r[0]=="E"}
        refs={p:median(width[i] for i in nonfinal if i//29==p) for p in {i//29 for i in width}}
        counts=defaultdict(Counter)
        for r in rows:
            if r[0]=="C":
                n=int(r[1])
                typ="overflow" if len(r[6])+int(r[8])>budget[n] else "equal" if len(r[6])+int(r[8])==budget[n] else "room"
                ratio=width[n]/refs[n//29]
                counts["slack" if ratio<=.6 else "tight" if ratio>=.9 else "middle"][typ]+=1
        for view,c in counts.items():
            assert all(v["views"][view][k]==n for k,n in c.items())
        assert sum(sum(c.values()) for c in counts.values())==sum(v["counts"].values())

def workshop():
    for name in ("workshop_sparse_books","workshop_sparse_exact_gaps"):
        books=[read(path) for path in (D/name).glob("*.json")]
        assert len(books)==10
        for arm,truth in (("true",[0,0]),("six",[10,1]),("shuffle",[10,5])):
            assert all(b[arm]["lines"]==150 for b in books)
            assert [sum(bool(b[arm]["failed"][i]) for b in books) for i in (0,1)]==truth

if __name__=="__main__":
    psalter()
    generator()
    workshop()
    print("Verified paired historical counts, raw-event geometry, and both book decisions.")
