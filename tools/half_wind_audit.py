"""Independent enumeration and calibration replay for the sixteen-place historical wind test."""
from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import sqlite3

ROOT=Path(__file__).resolve().parents[1]


def maximum(words, phase):
    seq=words[phase:]+words[:phase]
    eligible=[]
    for j in range(0,16,2):
        possible=set()
        for k in range(len(seq[j])-2):
            s=seq[j][k:k+3]
            if re.fullmatch("[a-z]{3}",s) and s in seq[(j-1)%16] and s in seq[(j+1)%16]:
                possible.add(s)
        eligible.append(sorted(possible) or [None])
    # Adding a feasible component never erases a success on either side.
    # Edges with incompatible choices simply contribute zero.
    join=[]
    for j in range(8):
        s=seq[2*j+1]
        positions=defaultdict(list)
        for i in range(len(s)-2):positions[s[i:i+3]].append(i)
        join.append({(x,y) for x in eligible[j] for y in eligible[(j+1)%8]
                     if x and y and x!=y and any(abs(a-b)>=3 for a in positions[x] for b in positions[y])})
    best=0
    for path in product(*eligible):
        best=max(best,sum((path[i],path[(i+1)%8]) in join[i] for i in range(8)))
        if best==8:break
    return best


def fit_rows():
    path=ROOT/"data/processed/corpus.sqlite3"
    m=json.loads((ROOT/"data/metadata/folio_split.json").read_bytes())
    items=[]
    with sqlite3.connect(path.as_uri()+"?mode=ro",uri=True) as conn:
        for i in range(1,57):
            name="f"+str(i)
            if m.get(name,{}).get("split")!="train":continue
            lines=defaultdict(dict)
            for w,page,blob in conn.execute("SELECT source_id,page,record_json FROM loci WHERE split='train' AND folio_group=? AND source_id IN ('ZL','IT') AND locus_type='P0'",(name,)):
                if page not in m[name]["pages"]:raise RuntimeError("Invalid ownership")
                r=json.loads(blob)
                if r["effective_variables"].get("I")!="H" or r["flags"] or r["invalid_locus"] or "linked_fragment" in r["line_analysis_exclusions"]:continue
                raw="".join(r["segments"])
                if re.fullmatch("[a-z]+",raw):lines[page,int(r["locus_number"])][w]=raw
            items.extend((name,p,n,z["IT"]) for (p,n),z in sorted(lines.items()) if len(z)==2 and z["IT"]==z["ZL"])
    return items


def pair(seed,windows,widths):
    def index(tag,size):
        msg="|".join(("E2370",str(seed),tag))
        return int(sha256(msg.encode()).hexdigest(),16)%size
    keys=[]
    trial=0
    while len(keys)<8:
        values=windows[3];pick=values[index("key"+str(trial),len(values))]
        if pick not in keys:keys.append(pick)
        trial+=1
    samples=[[],[]]
    for j,width in enumerate(widths):
        options=windows[width]
        fill=options[index("fill"+str(j),len(options))]
        places=list(range(width-2))
        possible=[(a,b) for a in places for b in places if a+3<=b or b+3<=a] if j%2 else [(a,) for a in places]
        loc=possible[index("pos"+str(j),len(possible))]
        for label,out in enumerate(samples):
            positions={loc[0]:keys[j//2]}
            if len(loc)==2:positions[loc[1]]=keys[(j//2+(3 if label else 1))%8]
            out.append("".join(next((v[i-k] for k,v in positions.items() if k<=i<k+3),c) for i,c in enumerate(fill)))
    return samples


def audit():
    expected=json.loads((ROOT/"results/E2370/calibration.json").read_bytes())
    labels=json.loads((ROOT/"literature/notes/wind_chart_labels_2026-11-26.json").read_bytes())
    scores=lambda v:[maximum(v,0),maximum(v,1)]
    gates=[]
    for key,strings in labels.items():
        wheel=["".join(c for c in s.lower() if c.isalpha()) for s in strings]
        principal=wheel[::2];half=wheel[1::2]
        def combine(order):return [w for i,j in enumerate(order) for w in (principal[i],half[j])]
        shifts=[scores(combine([(j+step)%8 for j in range(8)])) for step in (-1,1)]
        shuffled=[]
        for seed in range(200):
            order=sorted(range(8),key=lambda i:sha256(("E2370|order|%d|%d"%(seed,i)).encode()).hexdigest())
            shuffled.append(scores(combine(order)))
        true=scores(wheel)
        false=sum(any(x>=6 for x in v) for v in shuffled)
        ok=true[0]>=6 and all(max(v)<6 for v in shifts) and false<=10
        if dict(correct=true,shifts=shifts,shuffled=shuffled,false=false,passes=ok)!=expected["plates"][key]:
            raise ValueError("Historical control mismatch")
        print(key,true,shifts,false,ok,flush=True)
        gates.append(ok)
    rows=fit_rows()
    if len(rows)!=expected["rows"] or sha256(json.dumps(rows,separators=(",",":")).encode()).hexdigest()!=expected["stock_sha256"]:
        raise ValueError("Independent source inventory mismatch")
    widths=[14,13,12,11,10,9,10,8,10,15,10,9,11,9,14,11]
    windows={k:[w[i:i+k] for *_,w in rows for i in range(len(w)-k+1)] for k in {3,*widths}}
    results=[]
    for s in range(200):
        results.append([scores(w) for w in pair(s,windows,widths)])
    true=sum(r[0][0]>=6 for r in results);false=sum(max(r[1])>=6 for r in results)
    if (results!=expected["designs"] or true!=expected["detected"] or false!=expected["false"] or
            (all(gates) and true>=160 and false<=10)!=expected["passed"]):
        raise ValueError("Synthetic score or joint gate differs")
    print("Known positives and one-neighbor foils:",true,false,flush=True)


if __name__=="__main__":
    audit()
