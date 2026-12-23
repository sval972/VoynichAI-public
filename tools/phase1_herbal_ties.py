"""Count tied whole-sheet placements on the frozen field, without querying any manuscript."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import permutations,product
from math import factorial,prod
from hashlib import sha256
import json
from pathlib import Path

BASE=Path("results/preparation/phase1")


def groups():
    sizes=json.loads((BASE/"herbal_word_support/counts.json").read_bytes())["by_side"]
    pages=json.loads((BASE/"herbal_geometry.json").read_bytes())["pages"]
    sheets=defaultdict(lambda:defaultdict(list))
    for p in pages:
        n=sizes.get(p["page"],{}).get("both",0)
        if n>=44:
            key=(p["side"],p["split"],*p["records"][0][1:3],n//44)
            sheets[tuple(p["sheet"])][p["leaf"]].append((key,p["page"]))
    strata=defaultdict(list)
    for sh,leaves in sheets.items():
        # Stable within-sheet slots. Comparable leaves order by frozen signature,
        # then physical leaf number only to break any duplicate signature.
        sigs=sorted((tuple(sorted(v[0] for v in sides)),leaf) for leaf,sides in leaves.items())
        signature=tuple(v for v,_ in sigs)
        slots=[page for _,leaf in sigs for _,page in sorted(leaves[leaf])]
        strata[signature].append((sh,slots))
    return sorted([sorted(v) for v in strata.values()])


def tied(profiles):
    return prod(factorial(n) for group in profiles for n in Counter(group).values())


def distribution(sizes,dims,p):
    # A feature has two categories with frequency p; treat dimensions in this
    # specific hypothetical panel as independent, then retain each sheet intact.
    result={1:F(1)}
    for k,d in zip(sizes,dims,strict=True):
        s2=(p*p+(1-p)**2)**d
        s3=(p**3+(1-p)**3)**d
        freq={1:{1:F(1)},2:{1:1-s2,2:s2},
              3:{1:1-3*s2+2*s3,2:3*(s2-s3),6:s3}}[k]
        assert sum(freq.values())==1 and min(freq.values())>=0
        nxt=defaultdict(F)
        for a,x in result.items():
            for b,y in freq.items():nxt[a*b]+=x*y
        result=nxt
    return {i:v for i,v in result.items() if v}


def main():
    gs=groups()
    sizes=[len(g) for g in gs]
    width=[len(g[0][1]) for g in gs]
    order=list(product(*(list(permutations(range(k))) for k in sizes)))
    assert len(order)==48 and sum(sizes)==16 and sum(k*w for k,w in zip(sizes,width))==28
    samples={}
    for name,d,p in (("one binary state repeated on every side",[1]*len(gs),F(1,2)),
                     ("one fair binary trait per side",width,F(1,2)),
                     ("rare binary trait per side",width,F(1,10)),
                     ("two fair traits per side",[2*w for w in width],F(1,2)),
                     ("three fair traits per side",[3*w for w in width],F(1,2)),
                     ("four fair traits per side",[4*w for w in width],F(1,2)),
                     ("two fair traits with all triple-stratum positions ungradeable",
                      [0 if k==3 else 2*w for k,w in zip(sizes,width)],F(1,2)),
                     ("one fair trait, only first ordered side gradeable",[1]*len(gs),F(1,2))):
        dist=distribution(sizes,d,p)
        cap=sum(x for n,x in dist.items() if n<=2)
        # Assign the most distinct attainable profiles, then enumerate all 48 placements.
        profiles=[[i%(2**n) for i in range(k)] for k,n in zip(sizes,d)]
        image=lambda perm:tuple(tuple(profiles[j][i] for i in pp) for j,pp in enumerate(perm))
        ties=Counter(image(o) for o in order)
        m=tied(profiles)
        assert set(ties.values())=={m} and min(dist)==m
        samples[name]=dict(components=d,positive_frequency=str(p),best_ties=m,best_exact_tail=str(F(m,48)),
                          probability_ceiling=str(cap),probability_ceiling_decimal=float(cap),
                          tie_probabilities={k:str(v) for k,v in sorted(dist.items())})
    # Exhaustive tiny binary fixture tests the occupancy formula independently.
    cases=Counter(tied([v[:3],v[3:]]) for v in product((0,1),repeat=5))
    assert {i:F(v,32) for i,v in cases.items()}==distribution([3,2],[1,1],F(1,2))
    result=dict(sheets=gs,placements=order,stratum_sizes=sizes,side_slots=width,examples=samples,
                field_sha256=sha256((BASE/"herbal_word_support/counts.json").read_bytes()).hexdigest())
    raw=(json.dumps(result,indent=2,sort_keys=True)+"\n").encode()
    dest=BASE/"herbal_word_support/tied_placements_full_menu.json"
    if dest.exists():assert dest.read_bytes()==raw
    else:dest.write_bytes(raw)
    print(list(zip(sizes,width)),[(k,r["best_exact_tail"],round(r["probability_ceiling_decimal"],4)) for k,r in samples.items()])


if __name__=="__main__":main()
