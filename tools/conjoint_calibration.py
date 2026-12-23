"""Historical recipe-book localization controls for E2368. Never queries a manuscript target."""
from fractions import Fraction
from hashlib import sha256
import json
from statistics import mean

from tools.conjoint_opportunity import ROOT, openings, matched_alternatives

OUT=ROOT/"results/E2368/calibration.json"
HASHES={"V.a.140":"5ea7f08601949f4b736ed4444928205230a5719f9a78b3b275f17ecb818cff1e",
        "V.a.456":"63d5cf2d2b4f52d899fc2347be1233e9457a8cd0e11c6ec6ce951bddbde03181"}


def contests(blocks):
    forward=matched_alternatives(blocks)
    reverse=matched_alternatives({-k:v for k,v in blocks.items()})
    incoming={-k-1:-alt for k,alt in reverse.items()}
    return {k:[(k,v) for v in [forward.get(k)] if v is not None]+
              [(v,k+1) for v in [incoming.get(k)] if v is not None]
            for k in sorted(set(forward)|set(incoming))}


def edge(source,destination):
    e,p=source[3],source[2]
    b,i=destination[:2]
    return 3*len(e&b)-len(p&b)-len(e&i)-len(p&i)


def evaluate(blocks,cases):
    edges={k:tuple(set(t)-{None} for t in (v[:24],v[24:48],v[-48:-24],v[-24:])) for k,v in blocks.items()}
    margins={k:[edge(edges[k],edges[k+1])-edge(edges[a],edges[b]) for a,b in wrong] for k,wrong in cases.items()}
    credits={k:mean(Fraction(1+(x>0)-(x<0),2) for x in ds) for k,ds in margins.items()}
    strata=[mean(v for k,v in credits.items() if (k//8)%2==z) for z in [0,1]]
    overall=mean(credits.values())
    return {"deltas":list(margins.values()),"overall":str(overall),"strata":list(map(str,strata)),
            "passes_absolute":overall>=Fraction(3,5) and min(strata)>=Fraction(1,2)}


def reordered(book,seed,blocks):
    result={}
    for k,words in blocks.items():
        prefix=f"E2368|{book}|{seed}|{k}|".encode()
        order=sorted(range(len(words)),key=lambda j:sha256(prefix+str(j).encode()).digest())
        result[k]=[words[j] for j in order]
    return result


def controls():
    result={}
    for book,h in HASHES.items():
        path=ROOT/"literature/raw/FOLGER_PAGE_ORDER"/(book+".docx")
        if sha256(path.read_bytes()).hexdigest()!=h:raise ValueError("Source changed")
        blocks={k:v for k,v in openings(path).items() if len(v)>=48}
        cases=contests(blocks)
        expected=(33,15) if book=="V.a.140" else (45,33)
        if (len(cases),sum(len(v)==2 for v in cases.values()))!=expected:raise ValueError("Manifest mismatch")
        correct=evaluate(blocks,cases)
        backward=evaluate({k:v[::-1] for k,v in blocks.items()},cases)
        draws=[evaluate(reordered(book,s,blocks),cases) for s in range(200)]
        cutoff=sorted(Fraction(d["overall"]) for d in draws)[189]
        false=sum(d["passes_absolute"] for d in draws)
        result[book]=dict(contests=cases,correct=correct,reverse=backward,draws=draws,p95=str(cutoff),
                          false_positive_count=false,passes=(correct["passes_absolute"] and not backward["passes_absolute"]
                          and Fraction(correct["overall"])>cutoff and false<=10))
    return result


if __name__=="__main__":
    result=controls()
    raw=(json.dumps(result,separators=(",",":"),sort_keys=True)+"\n").encode()
    OUT.parent.mkdir(exist_ok=True,parents=True)
    if OUT.exists() and OUT.read_bytes()!=raw:raise ValueError("Previous calibration differs")
    OUT.write_bytes(raw)
    for key,r in result.items():
        print(key,r["correct"]["overall"],r["correct"]["strata"],r["reverse"]["overall"],r["p95"],r["false_positive_count"],r["passes"])
