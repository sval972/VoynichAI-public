"""Use the two previously released numeric files only. No corpus imports."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import comb, prod
from pathlib import Path
import json

ROOT=Path("results/preparation/phase1/actual_line_geometry")
PINS={"roster.json":"b3e473d9c2c5cc535112541f80259942459f553171152866e4024379c2c7026d",
      "new_widths.json":"04fe22e12898252dedd15e033792ffb5e1dea9b016838a9c437069dc72f2a6fb"}
DEST=Path("results/preparation/phase1/line_width_agreement_bound.json")


def need(test):
    if not test:
        raise ValueError("cross-check failed")


def mass(n,x):
    return Fraction(comb(n,x)*19**x,20**n)


def maximum(x):
    n=20*x//19
    return n,mass(n,x)


def tail(probs,k):
    dp=[Fraction(1)]
    for p in probs:
        nxt=[Fraction(0)]*(len(dp)+1)
        for j,v in enumerate(dp):
            nxt[j]+=v*(1-p)
            nxt[j+1]+=v*p
        dp=nxt
    need(sum(dp)==1)
    return sum(dp[k:])


def fixture():
    for x in range(41):
        n,p=maximum(x)
        need(p==max(mass(i,x) for i in range(x,n+12)))
        if x and x%19==0:
            need(mass(n-1,x)==p)
    probs=[maximum(x)[1] for x in (3,19,21)]
    for k in range(5):
        expected=sum(prod(p if b else 1-p for b,p in zip(bits,probs)) for bits in product((0,1),repeat=3) if sum(bits)>=k)
        need(tail(probs,k)==expected)


def main():
    fixture()
    sources={}
    for name,h in PINS.items():
        raw=(ROOT/name).read_bytes()
        need(sha256(raw).hexdigest()==h)
        sources[name]=json.loads(raw)
    receipt=sources["new_widths.json"]
    need(receipt["roster"]==PINS["roster.json"])
    widths=receipt["missing_width_projection"]
    by={"IT":{},"ZL":{}}
    for row in sources["roster.json"]["rows"]:
        if row["stratum"]!=["1","A","H"]:
            continue
        w,l=row["witness"],row["locator"]
        need(l not in by[w] and row["split"] in ("train","validation") and l.startswith(row["page"]+"."))
        pair=row["measured"]
        if pair is None:
            pair=widths[w+"/"+l]
        else:
            need(w+"/"+l not in widths)
        need(type(pair[0]) is int and pair[0]>=3)
        by[w][l]=(tuple(row[k] for k in ("group","sheet","page","split")),pair[0],row["words"])
    shared=sorted(by["IT"].keys() & by["ZL"].keys())
    need(len(shared)==28)
    values={w:[source[l][1] for l in shared] for w,source in by.items()}
    need([sum(values[w]) for w in ("IT","ZL")]==[741,743])
    need(all(by["IT"][l][0]==by["ZL"][l][0] for l in shared))
    dif=[z-i for i,z in zip(values["IT"],values["ZL"],strict=True)]
    out=dict(pins=PINS,lines=len(shared),sheets=len({by["IT"][l][0][1] for l in shared}),
             pages=len({by["IT"][l][0][2] for l in shared}),equal_words=sum(by["IT"][l][2]==by["ZL"][l][2] for l in shared),
             total_widths=[741,743],signed_zl_minus_it=dict(Counter(dif)),absolute=dict(Counter(map(abs,dif))),
             min_deletions=sum(map(abs,dif)),directions={})
    for w,x in values.items():
        probs=[maximum(v)[1] for v in x]
        result=tail(probs,dif.count(0))
        out["directions"][w]=dict(max_expected=float(sum(probs)),equal_or_more_upper=float(result),
                                   numerator=str(result.numerator),denominator=str(result.denominator))
    with DEST.open("x",encoding="utf-8") as f:
        json.dump(out,f,sort_keys=True,indent=2)
        f.write("\n")


if __name__=="__main__":
    main()

