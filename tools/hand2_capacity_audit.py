"""Verify archived capacity witnesses by independent substring/role lookup."""
import gzip
import hashlib
from itertools import combinations_with_replacement, product
import json
from pathlib import Path

BASE=Path("results/E2393/r02")
OUT=Path("results/feasibility/hand2_capacity")


def original(name):
    unit="compound" if name!="literal" else "raw"
    c=json.loads(gzip.decompress((BASE/f"hand2_{unit}.json.gz").read_bytes()))["payload"]["certificate"]
    subst=str.maketrans(dict(C="ch",S="sh",F="cfh",P="cph",K="ckh",T="cth"))
    cv=(lambda w:w.translate(subst)) if name=="expanded" else (lambda w:w)
    return ([set(map(cv,r)) for r in c["stocks"]],
            {cv(w):list(map(cv,ps)) for w,ps in zip(c["words"],c["cuts"],strict=True)},
            {cv(w):n for w,n in zip(c["words"],c["counts"],strict=True)})


def cuts(word):
    return {(word[:i], word[i:j], word[j:]) for i,j in combinations_with_replacement(range(len(word)+1),2)}


def check_toy():
    from tools.hand2_recut import batch, prescribed, reserve
    # Here middle empty is absent. Padding consumes its single required slot.
    stocks=[{"","a"},{"x"},{"","b"}]
    choices={"axb":["a","x","b"], "xb":["","x","b"]}
    counts={"axb":3,"xb":1}
    checked=0
    for a,b in product(cuts("axb"),cuts("xb")):
        targets={w:(len(p[0]),len(p[0])+len(p[1])) for w,p in zip(choices,[a,b])}
        w=prescribed(stocks,choices,targets,counts,4)
        literal={"".join(p) for p in product(*w["stocks"])}
        assert counts.keys()<=literal and w["assignments"]=={"axb":list(a),"xb":list(b)}
        checked+=1
    padded,free=reserve(stocks,3)
    assert free==[1,1,1] and all("" in r for r in padded)
    from itertools import combinations
    possibilities=["mn","nm","nn","mm","yy"]
    for novel in combinations(possibilities,3):
        w=batch(stocks,choices,counts,novel,3)
        assert (set(novel)|counts.keys())<={"".join(p) for p in product(*w["stocks"])}
    assert len(cuts("x"))==3 and all(sum(bool(p) for p in s)==1 for s in cuts("x"))
    return dict(simultaneous_cut_pairs=checked,novel_batches=10,one_character_role_assignments=3)


def main():
    small=check_toy()
    summary=json.loads((OUT/"summary.json").read_bytes())
    results={}
    for unit,meta in summary.items():
        old,assign,counts=original(unit)
        blob=(OUT/(unit+".json.gz")).read_bytes()
        assert hashlib.sha256(blob).hexdigest()==meta["sha256"]
        row=json.loads(gzip.decompress(blob))
        chosen=set(row["selected"])
        assert len(chosen)==meta["free_recuts"]==min(44-len(r) for r in old)
        assert row["counts"]==counts and sum(counts.values())==528
        capacity=sum(44-len(r|{""}) for r in old)
        assert len(set(row["novel"]))==capacity
        for variant,wit in row["witnesses"].items():
            sets=list(map(set,wit["stocks"]))
            assert all(len(s)==len(bank)<=44 and orig<=s for s,bank,orig in zip(sets,wit["stocks"],old,strict=True))
            dictionary=wit["assignments"]
            assert set(dictionary)==(counts.keys()|set(row["novel"]) if variant=="novel" else counts.keys())
            for word,ps in dictionary.items():
                assert tuple(ps) in cuts(word) and all(ps[r] in sets[r] for r in range(3))
                if word in counts and (variant=="novel" or word not in chosen):
                    assert ps==assign[word]
            if variant=="novel":
                # Enumerate the ENTIRE old product. No novel string was generated pre-addition.
                assert set(row["novel"]).isdisjoint({"".join(p) for p in product(*old)})
        assert all(row["witnesses"]["A"]["assignments"][w]!=row["witnesses"]["B"]["assignments"][w] for w in chosen)
        results[unit]=dict(verified_original_types=len(counts),verified_original_occurrences=sum(counts.values()),
                           contrasting_type_assignments=len(chosen),novel_strings=capacity)
    (OUT/"audit.json").write_text(json.dumps(dict(fixtures=small,results=results),indent=2)+"\n")
    print(small,results)


if __name__=="__main__":
    main()
