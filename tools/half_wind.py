"""Cyclic fixed-component test, with historical controls and anonymized width-matched examples."""
from bisect import bisect_right
from hashlib import sha256
import json
import re
import sqlite3

from tools.f49_tally import DATABASE, MANIFEST, ROOT

CHARTS = ROOT / "literature/notes/wind_chart_labels_2026-11-26.json"
OUT = ROOT / "results/E2370"
WIDTHS = (14,13,12,11,10,9,10,8,10,15,10,9,11,9,14,11)


def triples(text):
    return {text[j:j+3] for j in range(len(text)-2) if text[j:j+3].isalpha()}


def separate(text, a, b):
    if a is None or b is None or a == b:
        return False
    if a not in text or b not in text:
        return False
    return text.find(a)+3 <= text.rfind(b) or text.find(b)+3 <= text.rfind(a)


def score(ring, parity, uncertain=frozenset()):
    """Return the highest simultaneous lower score and an optimistic uncertainty ceiling."""
    if len(ring)!=16 or parity not in (0,1):
        raise ValueError("Expected a 16-sector wheel")
    pos = [(2*i+parity)%16 for i in range(8)]
    mids = [(j+1)%16 for j in pos]
    sets = list(map(triples,ring))
    choices = [sorted(sets[j]&sets[(j-1)%16]&sets[(j+1)%16])+[None] for j in pos]
    free = [any((k+d)%16 in uncertain for d in range(-2,3)) for k in mids]
    def best(optimistic):
        maximum = 0
        for first in choices[0]:
            prev = {first:0}
            for i in range(8):
                dest = [first] if i==7 else choices[i+1]
                prev = {b:max(v+int((optimistic and free[i]) or separate(ring[mids[i]],a,b))
                              for a,v in prev.items()) for b in dest}
            maximum = max(maximum,prev[first])
        return maximum
    low=best(False)
    return low,best(True) if uncertain else low


def shuffle(ring,parity,seed):
    points=[(2*i+parity+1)%16 for i in range(8)]
    order=sorted(range(8),key=lambda j:sha256(f"E2370|order|{seed}|{j}".encode()).digest())
    result=ring.copy()
    for j,i in enumerate(order):
        result[points[j]]=ring[points[i]]
    return result


def two_scores(ring):
    return [score(ring,p)[0] for p in (0,1)]


def source_stock():
    manifest=json.loads(MANIFEST.read_bytes())
    rows=[]
    with sqlite3.connect(DATABASE.as_uri()+"?mode=ro",uri=True) as db:
        for n in range(1,57):
            g=f"f{n}"
            if manifest.get(g,{}).get("split")!="train":
                continue
            by={}
            for page,number,w,raw in db.execute("""SELECT page,CAST(json_extract(record_json,'$.locus_number') AS INTEGER),
                    source_id,record_json FROM loci WHERE folio_group=? AND split='train' AND locus_type='P0'
                    AND source_id IN ('IT','ZL')""",(g,)):
                if page not in manifest[g]["pages"]:
                    raise ValueError("Misowned fit row")
                r=json.loads(raw)
                if (r["effective_variables"].get("I")!="H" or r["invalid_locus"] or r["flags"]
                        or "linked_fragment" in r["line_analysis_exclusions"]):
                    continue
                t=r["text_without_comments"].replace(".","")
                if not re.fullmatch("[a-z]+",t):
                    continue
                by.setdefault((page,number),{})[w]=t
            for (page,number),v in sorted(by.items()):
                if set(v)=={"ZL","IT"} and v["ZL"]==v["IT"]:
                    rows.append((g,page,number,v["ZL"]))
    return rows


def make_drawer(rows):
    totals={}
    for size in {3,*WIDTHS}:
        ends=[]
        total=0
        for *_,text in rows:
            total+=max(0,len(text)-size+1)
            ends.append(total)
        totals[size]=ends
    def draw(seed,tag,n):
        return int.from_bytes(sha256(f"E2370|{seed}|{tag}".encode()).digest(),"big")%n
    def snippet(seed,tag,size):
        ends=totals[size]
        k=draw(seed,tag,ends[-1])
        j=bisect_right(ends,k)
        off=k-(ends[j-1] if j else 0)
        return rows[j][-1][off:off+size]
    def simulate(seed):
        keys=[]
        attempt=0
        while len(keys)<8:
            t=snippet(seed,f"key{attempt}",3)
            if t not in keys:keys.append(t)
            attempt+=1
        good=[];wrong=[]
        for j,size in enumerate(WIDTHS):
            base=snippet(seed,f"fill{j}",size)
            anchor=j//2
            x=keys[anchor]
            if j%2==0:
                k=draw(seed,f"pos{j}",size-2)
                word=base[:k]+x+base[k+3:]
                good.append(word);wrong.append(word)
            else:
                opts=[(a,b) for a in range(size-2) for b in range(size-2) if abs(a-b)>=3]
                a,b=opts[draw(seed,f"pos{j}",len(opts))]
                for out,delta in [(good,1),(wrong,3)]:
                    text=list(base)
                    text[a:a+3]=x
                    text[b:b+3]=keys[(anchor+delta)%8]
                    out.append("".join(text))
        return good,wrong
    return simulate


def calibration():
    panels={}
    for book,labels in json.loads(CHARTS.read_bytes()).items():
        ring=[re.sub("[^a-z]","",s.lower()) for s in labels]
        shifts=[]
        for k in (-1,1):
            bad=[ring[(j+2*k)%16] if j%2 else s for j,s in enumerate(ring)]
            shifts.append(two_scores(bad))
        mixed=[two_scores(shuffle(ring,0,s)) for s in range(200)]
        truth=two_scores(ring)
        false=sum(max(r)>=6 for r in mixed)
        panels[book]=dict(correct=truth,shifts=shifts,shuffled=mixed,false=false,
                          passes=truth[0]>=6 and max(map(max,shifts))<6 and false<=10)
    stock=source_stock()
    simulate=make_drawer(stock)
    designs=[]
    for s in range(200):
        good,bad=simulate(s)
        designs.append([two_scores(good),two_scores(bad)])
    detected=sum(r[0][0]>=6 for r in designs)
    false=sum(max(r[1])>=6 for r in designs)
    return dict(plates=panels,rows=len(stock),stock_sha256=sha256(json.dumps(stock,separators=(",",":")).encode()).hexdigest(),
                designs=designs,detected=detected,false=false,
                passed=all(v["passes"] for v in panels.values()) and detected>=160 and false<=10)


if __name__=="__main__":
    res=calibration()
    OUT.mkdir(exist_ok=True,parents=True)
    p=OUT/"calibration.json"
    data=(json.dumps(res,sort_keys=True,separators=(",",":"))+"\n").encode()
    if p.exists() and p.read_bytes()!=data:raise ValueError("Previous controls differ")
    p.write_bytes(data)
    for k,v in res["plates"].items():print(k,v["correct"],v["shifts"],v["false"],v["passes"])
    print(res["rows"],res["detected"],res["false"],res["passed"])
