"""Score only external observer descriptions; native input is aggregate geometry."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json

ROOT=Path("results/preparation/20261203_degree_masks")
N=30
CLASSES=("bow","fish","fire","snake","bird")
POSITIVE={("Pisces",29):"fish",("Scorpio",12):"snake",("Scorpio",30):"snake",
          ("Aries",12):"bird",("Pisces",6):"bird",("Scorpio",8):"bird"}
# The blind observer gave this a clear bird reading, but the reference
# assessment did not independently resolve the small object carried here.
UNCERTAIN_CLEAR={("Pisces",16)}


def external():
    keys=json.loads((ROOT/"external_custody.json").read_bytes())
    original=json.loads((ROOT/"external_observations.json").read_bytes())
    assert len(keys)==len(original)==120 and set(original)=={str(r["card"]) for r in keys}
    rows={}
    for sign in ("Aries","Pisces","Sagittarius","Scorpio"):
        ring=[r for r in keys if r["sign"]==sign]
        assert sorted(r["degree"] for r in ring)==list(range(1,N+1))
        quality=Counter()
        intervals={c:[0,0] for c in CLASSES}
        for r in ring:
            pos=sign,r["degree"]
            read=original[str(r["card"])]
            quality[read["quality"]]+=1
            for c in CLASSES:
                low,high=intervals[c]
                if POSITIVE.get(pos)==c:
                    assert read["quality"]=="clear" and c in read["description"].lower()
                    low+=1;high+=1
                elif read["quality"]!="clear" or pos in UNCERTAIN_CLEAR:
                    high+=1
                intervals[c]=[low,high]
        rows[sign]=dict(quality=quality,intervals=intervals)
    def limits(a,b):
        return {c:dict(worst_native_missing=rows[a]["intervals"][c][0]-rows[b]["intervals"][c][1]-1,
                       absence_only_missing=rows[a]["intervals"][c][0]-1,
                       native_hits_to_exceed_foil=rows[b]["intervals"][c][1]+1)
                for c in CLASSES}
    tests={f"{a}/{b}":limits(a,b) for a,b in (("Aries","Pisces"),("Pisces","Aries"),
                                                ("Sagittarius","Scorpio"),("Scorpio","Sagittarius"))}
    # Verify the worst-case disjointness rule directly for every count/coverage.
    for low in range(N+1):
        for high in range(N+1):
            for m in range(N+1):
                assert (max(0,low-m)>min(high,N-m))==(m<=low-high-1)
    return dict(source_observer_sha256=sha256((ROOT/"external_observations.json").read_bytes()).hexdigest(),
                signs=rows,tests=tests,
                negative_limit="Optimistic for specificity: grant a source-checked clear picture without the category a negative. Further clipping uncertainty can only widen these ranges.")


def possibilities(rows,a,b,n):
    # A reading on n visible stations has 30-n unknowns. Compute every
    # attainable number of hits without ever consulting a manuscript category.
    def fits(sign,c,k):
        low,high=rows[sign]["intervals"][c]
        return max(low,k)<=min(high,k+N-n)
    return {c:[k for k in range(n+1) if fits(a,c,k) and not fits(b,c,k)] for c in CLASSES}


def native_counts():
    records=json.loads((ROOT/"layout_key.json").read_bytes())["records"]
    qc=json.loads((ROOT/"leakage.json").read_bytes())
    assert len({r["key"] for r in records})==len(records)==45
    eligible={r["handle"]:r for r in records if r["exported"]}
    grades={k.removesuffix(".png"):v for k,v in qc.items()}
    assert grades.keys()==eligible.keys()
    rows=external()["signs"]
    out={}
    for face,a,b in (("f71r","Aries","Pisces"),("f73v","Sagittarius","Scorpio")):
        stations=[r for r in records if r["face"]==face]
        pool={r["handle"] for r in stations if r["exported"]}
        clear=sum(grades[h]["ink"]==grades[h]["layout"]=="none" and grades[h]["extent"]=="complete" for h in pool)
        mins={}
        for src,rival in [(a,b),(b,a)]:
            counts=[i for i in range(31) if any(possibilities(rows,src,rival,i).values())]
            mins[src]=min(counts) if counts else None
        out[face]=dict(located=len(stations),layout_candidates=len(pool),leakage_pass=clear,
            after_layout_only={src:possibilities(rows,src,rival,len(pool)) for src,rival in [(a,b),(b,a)]},
            after_qc={src:possibilities(rows,src,rival,clear) for src,rival in [(a,b),(b,a)]},
            minimum_observable_for_any_single_category_favorable_result=mins)
    return out
if __name__=="__main__":
    (ROOT/"historical_bounds.json").write_text(json.dumps(external(),indent=2)+"\n")
    if (ROOT/"leakage.json").exists():
        (ROOT/"coverage_bounds.json").write_text(json.dumps(native_counts(),indent=2)+"\n")
