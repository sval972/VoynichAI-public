"""Freeze answer-free forecasts, run calibration, and grade once after review."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sys

from tools.anonymous_saga import Catalogue, DECOY, DONOR, RAW, TARGET, calls, pages
from tools.saga_lexicon import donor_seeds, forecast, geometry

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/"results/E2363"
SOURCES = {DONOR:"a7d5429d814e7bdd59f19ea812adb85392e8b3b0db179bbdd8a5aac9d4108132",
           TARGET:"4fe2f9f3978ef59b7137d1e8b64d280b2e0a94e274011d9d848f78d3f68ab17c",
           DECOY:"9116fa13db8e1e4dc181909657857fe26c0590a3e25aa543171c5f00ae94f99d"}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_sources():
    if any(digest(RAW/(name+".json"))!=value for name,value in SOURCES.items()):
        raise ValueError("Edition identity changed")


def encode(lemma):
    return sha256(lemma.encode()).hexdigest() if lemma else None


def write(name,value):
    p = OUT/(name+".json")
    data = (json.dumps(value,sort_keys=True,indent=1)+"\n").encode()
    if p.exists():
        if p.read_bytes()!=data:
            raise ValueError("Changed frozen artifact: "+name)
    else:
        p.write_bytes(data)


def metrics(rows):
    by_type = defaultdict(list)
    for r in rows:
        by_type[r["identity"]].append(r)
    strata = defaultdict(list)
    correct = missing = foil = Fraction()
    for records in by_type.values():
        calls_here = {r["prediction"] for r in records}
        if len(calls_here)!=1 or len(records)!=len({r["group"] for r in records}):
            raise ValueError("Type or physical leaf duplicated")
        band = 1 if len(records)==1 else 2 if len(records)<5 else 5
        strata[band].append(records)
        correct += Fraction(sum(r["prediction"]==r["truth"] for r in records),len(records))
        missing += Fraction(sum(r["truth"] is None for r in records),len(records))
    for types in strata.values():
        stock = Counter(rs[0]["prediction"] for rs in types)
        for records in types:
            foil += Fraction(sum(stock[r["truth"]] for r in records),len(records)*len(types))
    return [v/len(by_type) for v in (correct,foil,missing)]


def score(rows):
    strata = [None,*sorted({r["group"] for r in rows})]
    table = {}
    for g in strata:
        rs = [r for r in rows if r["group"]!=g]
        a,b,m = metrics(rs)
        table[g or "full"] = (a,b,m)
    q = Fraction
    if any(m>q(1,10) for a,b,m in table.values()):
        verdict = "unassessable"
    elif all(a>=q(1,2) and a-b-m>=q(1,4) for a,b,m in table.values()):
        verdict = "support"
    elif all(a+m<q(1,2) for a,b,m in table.values()) or all(a-b+m<q(1,4) for a,b,m in table.values()):
        verdict = "clear_failure"
    else:
        verdict = "inconclusive"
    return dict(decision=verdict,columns=["accuracy","permuted_expectation","missing"],
                rows={g:list(map(str,v)) for g,v in table.items()})


def coded(rows,book=None):
    return [dict(r,prediction=encode(r["prediction"]),
                 truth=encode(book[r["page"]][r["index"]][1]) if book is not None else None) for r in rows]


def prepare():
    check_sources()
    donor = pages(DONOR)
    index = Catalogue(donor)
    seeds = calls(index,donor,perturb=True)
    if any(r["page"]!=r["donor_page"] or r["start"]!=r["donor_start"] for r in seeds):
        raise ValueError("Corrupted self-copy acquired a wrong anchor")
    wrong = pages(DECOY)
    decoy_hits = calls(index,wrong)
    if len(seeds)<100 or len(decoy_hits)>sum(len(rs)//33 for rs in wrong.values())*0.01:
        raise ValueError("Recognition controls failed")
    fit = donor_seeds(seeds)
    for tag,shift,expected in [("positive",0,"support"),("offset",1,"clear_failure")]:
        rows = coded(forecast(donor,donor,fit,index.common,shift=shift),donor)
        decision = score(rows)
        print(tag,geometry(rows),decision["decision"],decision["rows"]["full"])
        write(tag,rows)
        write(tag+"_score",decision)
        if decision["decision"]!=expected:
            raise ValueError("Dictionary control failed")
    target = pages(TARGET)
    matches = calls(index,target)
    rows = coded(forecast(target,donor,matches,index.common))
    stats = geometry(rows)
    if stats["types"]<25 or stats["lexemes"]<20 or stats["leaves"]<8 or stats["type_leaves"]<250:
        raise ValueError("Insufficient held opportunities")
    write("forecasts",rows)
    write("design",dict(sources=SOURCES,positive_anchors=len(seeds),decoy_anchors=len(decoy_hits),
                        seeds=[{k:r[k] for k in ["page","start","donor_page","donor_start"]} for r in matches],
                        geometry=stats,forecasts_sha256=digest(OUT/"forecasts.json")))


def grade():
    raise ValueError("E2363 permanently closed before scoring. Both forecast rosters are retired.")


if __name__=="__main__":
    if sys.argv[1]=="prepare" and len(sys.argv)==3 and sys.argv[2]=="revision":
        OUT = OUT/"normalization_revision"
        OUT.mkdir(exist_ok=True)
    {"prepare":prepare,"grade":grade}[sys.argv[1]]()
