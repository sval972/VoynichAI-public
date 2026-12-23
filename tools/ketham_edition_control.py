"""Measure a preselected 12-entry physical run and test both edition directions."""
from collections import Counter
from hashlib import sha256
from itertools import permutations
from math import log,sqrt
from pathlib import Path
from statistics import mean
import json,random,re
RAW=Path("literature/raw/KETHAM_EDITION")
OUT=Path("results/preparation/ketham_editions")
# Read from printed framed text on PDF page 19. Keys stay on the grading side.
# Left to right within each physical tier. The final tier is Pisces, Aquarius.
LATIN=[("Aries",3),("Taurus",2),("Geminis",3),("Cancer",3),("Leo",4),("Virgo",3),
       ("Libra",5),("Scorpius",4),("Sagitarios",2),("Capricornius",2),("Piscis",3),("Aquarius",2)]
def spanish():
    raw=(RAW/"TEXT.CHS.txt").read_text("utf8").splitlines()
    start=next(i for i,s in enumerate(raw) if s.startswith("{MIN=.} ¶ Aries es signo"))
    end=next(i for i in range(start,len(raw)) if raw[i].startswith("{DIAG=."))
    out=[]
    for i in range(start,end):
        line=raw[i]
        if line.startswith("{MIN=.}"):
            word=line.split("¶",1)[1].strip().split()[0]
            name=re.sub(r"[<>]","",word)
            out.append([name,0])
        elif line.startswith(("{","[")) or not line.strip():continue
        out[-1][1]+=1
    assert [n for n,_ in out]==[n for n,_ in LATIN[:10]]+["Aquarius","Piscis"]
    return out

def shape(query,candidate):
    a,b=([log(t) for t in x] for x in (query,candidate))
    diffs=[(x-mean(a))-(y-mean(b)) for x,y in zip(a,b)]
    return sqrt(mean(v*v for v in diffs))

def choices(q,offer):
    ranked=sorted((shape(q,b),i) for i,b in offer)
    best=ranked[0][0]
    winners=[i for d,i in ranked if abs(d-best)<=1e-12]
    released=winners[0] if len(winners)==1 and best<=.20 and ranked[1][0]-best>=.10 else None
    return sorted(winners),released,best,ranked[1][0]-best

def run(src,dst,seed):
    rng=random.Random(seed)
    keys,values=zip(*dst)
    source,sv=zip(*src)
    result=[]
    for j in range(0,len(src),3):
        q=sv[j:j+3]
        key=source[j:j+3]
        true=next((i for i in range(10) if keys[i:i+3]==key),None)
        for condition in ("complete","removed"):
            if true is None and condition=="removed":continue
            pool=[i for i in range(10) if condition=="complete" or i!=true]
            local=rng.sample(range(10000,90000),len(pool))
            link=dict(zip(local,pool))
            offers=[(id_,values[i:i+3]) for id_,i in link.items()]
            rng.shuffle(offers)
            tops,call,dist,margin=choices(q,offers)
            target=true if condition=="complete" else None
            def best_by(scores):
                floor=min(scores.values())
                return [k for k,v in scores.items() if abs(v-floor)<=1e-12]
            length=best_by({k:abs(sum(values[k:k+3])/sum(values)-sum(q)/sum(sv)) for k in pool})
            position=best_by({k:abs(sum(values[:k])/sum(values)-sum(sv[:j])/sum(sv)) for k in pool})
            result.append(dict(query=j,condition=condition,gold=target,candidates=len(pool),
                best=[link[v] for v in tops],decision=link.get(call),min_distance=dist,margin=margin,
                length=length,relative_position=position))
    return result

def main():
    sp=spanish()
    out=dict(spanish=sp,latin=LATIN)
    for name,la in (("printed",LATIN),("leo_five",[(n,5 if n=="Leo" else l) for n,l in LATIN]),
                    ("calendar_order",LATIN[:10]+LATIN[-2:][::-1])):
        out[name]={}
        for i,(a,b) in enumerate(((sp,la),(la,sp))):
            trials=run(a,b,240112+i)
            out[name][("ES_LA","LA_ES")[i]]=trials
            pos=[r for r in trials if r["gold"] is not None]
            neg=[r for r in trials if r["gold"] is None]
            print(name,i,len(pos),len(neg),[(r["gold"],r["best"],r["decision"]) for r in pos],
                  'absent calls',sum(r["decision"] is not None for r in neg))
    # In every order the four intact triplets have exactly the same local scores.
    vs=[v for _,v in LATIN]
    blocks=[vs[i:i+3] for i in range(0,12,3)]
    for q in (sp[i:i+3] for i in range(0,12,3)):
        ns=[v for _,v in q]
        orig=sorted(shape(ns,b) for b in blocks)
        for alt in permutations(blocks):assert sorted(shape(ns,b) for b in alt)==orig
    # Re-run the true search including cross-block candidate windows after every block reorder.
    out["reordered"]={}
    for name,a,b in (("ES_LA",sp,LATIN),("LA_ES",LATIN,sp)):
        pieces=[b[j:j+3] for j in range(0,12,3)]
        hist=Counter()
        for order in permutations(range(4)):
            alt=[row for j in order for row in pieces[j]]
            trials=run(a,alt,240112)
            present=[r for r in trials if r["gold"] is not None]
            absent=[r for r in trials if r["gold"] is None]
            counts=(sum(r["best"]==[r["gold"]] for r in present),
                    sum(r["decision"]==r["gold"] for r in present),
                    sum(r["decision"] is not None for r in absent))
            hist[str(counts)]+=1
        out["reordered"][name]=dict(hist)
    out["orders_preserving_intact_block_scores"]=24
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/"length_offers.json").write_text(json.dumps(out,indent=2)+"\n")
if __name__=="__main__":main()
