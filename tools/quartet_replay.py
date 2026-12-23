"""Independent block scanning, six unordered edges and exact finite panel replay."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations
import json,re
from tools.quartet_native import OUT,encoded,inputs,release

def scan(rows):
    data={v:{} for v in ("IT","ZL")}
    counts=defaultdict(Counter)
    for (v,g,p),bl in rows.items():
        records=sorted(bl,key=lambda r:r["source_line_start"])
        terminals=[]
        for r in records:
            last=r["segments"][-1] if r["segments"] else ""
            reasons=[
                (r["locus_id"]=="f111r.14","masked"),(r["locus_type"] not in ("P0","P1"),"role"),
                (r["invalid_locus"] or r["locator"] not in ("@","+","*"),"locator"),
                (r["alphabet"] not in ("Eva-","EvaT"),"alphabet"),
                ("linked_fragment" in r["line_analysis_exclusions"],"linked"),
                (any(f in r["flags"] for f in ("drawing_interruption","truncated")),"interrupted"),
                (any(x not in ["%","$"] and not re.fullmatch("@[A-Z]=.",x) for x in r["inline_annotations"]),"annotation"),
                (len(last)<3 or any(c not in "abcdefghijklmnopqrstuvxyz" for c in last),"unknown_or_short"),
                (bool(r["boundaries"]) and r["boundaries"][-1]!="certain","uncertain_cut")]
            why=next((s for bad,s in reasons if bad),"usable")
            counts[v][why]+=1
            terminals.append(last if why=="usable" else None)
        for i in range(len(records)-3):
            four=records[i:i+4]
            words=tuple(terminals[i:i+4])
            if None in words:continue
            if any(b["locus_number"]!=a["locus_number"]+1 or "$" in a["inline_annotations"] or "%" in b["inline_annotations"] for a,b in zip(four,four[1:])):continue
            data[v][g,p,tuple(r["locus_id"] for r in four)]=words
    keys=set(data["IT"]).intersection(data["ZL"])
    data["AGREE"]={k:data["ZL"][k] for k in keys if data["ZL"][k]==data["IT"][k]}
    return data,counts,len(keys)

def evaluate(windows,sheets):
    by={}
    for (g,_,_),words in windows.items():
        t=by.setdefault(g,[0]*11)
        t[0]+=1
        suffix=[0,0,0]
        for i,j in combinations(range(4),2):
            k=1 if j-i==2 else 0 if (i,j) in ((0,1),(2,3)) else 2
            a,b=words[i],words[j]
            if a==b:t[7+k]+=1
            elif min(len(a),len(b))>=2:
                if a[:2]==b[:2]:t[4+k]+=1
                if a[-2:]==b[-2:]:suffix[k]+=1
        for k,h in enumerate(suffix):t[1+k]+=h
        t[-1]+=max(suffix)-suffix[1]
    summaries={}
    for omission in ["all"]+["group/"+g for g in by]+["sheet/"+s for s in {sheets[g] for g in by}]:
        use=[v for g,v in by.items() if omission not in ("group/"+g,"sheet/"+sheets[g])]
        n=sum(v[0] for v in use)
        rates=[sum(Fraction(x,2*row[0]) for x,row in zip(col,use))/len(use) for col in list(zip(*use))[1:]] if use else []
        margins=[]
        for k,rivals in ((1,(0,2)),(0,(1,2))):
            if rates:
                a=min(rates[k]-rates[r] for r in rivals)
                b=min(rates[k+3]-rates[r+3] for r in rivals)
                margins.extend((a,a-b))
        ok=len(use)>=12 and n>=100
        summaries[omission]=dict(groups=len(use),windows=n,support=ok,passes=bool(ok and margins[0]>=Fraction(3,100) and margins[1]>=Fraction(1,50)),rates=list(map(str,rates)),margins=list(map(str,margins)))
    intervals=[]
    for k in (0,1):
        m=[Fraction(r["margins"][k]) for r in summaries.values() if r["margins"]]
        intervals.append([str(min(m)),str(max(m))] if m else [])
    return dict(totals=by,scores=summaries,intervals=intervals)

def main():
    gate=release()
    with (OUT/"audit_started.json").open("xb") as f:f.write(encoded(gate))
    rows,sheets=inputs()
    decks,counts,common=scan(rows)
    panels={k:evaluate(v,sheets) for k,v in decks.items()}
    s=[r for p in panels.values() for r in p["scores"].values()]
    d="written_alternation" if all(r["passes"] for r in s) else "margins_failed" if all(r["support"] for r in s) else "insufficient_support"
    check=encoded(dict(release=gate,decision=d,panels=panels,sheets=sheets,row_dispositions=counts,common_readable_windows=common))
    assert check==(OUT/"result.json").read_bytes()
    import hashlib
    with (OUT/"audit.json").open("xb") as f:f.write(encoded(dict(result_sha256=hashlib.sha256(check).hexdigest(),decision=d,byte_identical=True)))
    print(d)
if __name__=="__main__":main()
