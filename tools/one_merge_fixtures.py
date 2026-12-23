"""Invented only. Independent exhaustive optima and public-size rehearsal."""
from collections import Counter
from copy import deepcopy
from itertools import combinations_with_replacement, permutations, product
import json
from random import Random
from time import process_time
from tempfile import TemporaryDirectory
from pathlib import Path

from tools.one_merge_list import solve
from tools.one_merge_audit import verify

SIZES=[8,6,5,18,11,22,13,9]


def dense(panel):
    names={v:i for i,v in enumerate(sorted(set().union(*map(set,panel))))}
    return [[names[s] for s in w] for w in panel]


def brute(panels):
    # Enumerate maps directly (with at most one collision), rather than choosing pairs.
    width=max(max(map(max,p))+1 for p in panels)
    keys=[[key for key in product(range(width),repeat=max(map(max,p))+1)
           if len(set(key))>=len(key)-1] for p in panels]
    opt=prof=1000
    for maps in product(*keys):
        merged=Counter(); types=Counter()
        for p,k in zip(panels,maps):
            mapped=[tuple(sorted(k[x] for x in w)) for w in p]
            merged|=Counter(mapped)
            types|=Counter(tuple(sorted(Counter(w).values())) for w in mapped)
        opt=min(opt,merged.total());prof=min(prof,types.total())
    return prof,opt


def main():
    t=process_time()
    words=[(0,),(0,0),(0,1),(0,2),(1,2)]
    small=[dense(p) for p in combinations_with_replacement(words,2)]
    for a,b in product(small,repeat=2):
        p=[a,b]
        checked=verify(p,solve(p),2)
        profile_min,true_min=brute(p)
        assert checked["profile_interval"]==[profile_min]*2
        lo,hi=checked["clear_slot_interval"]
        assert lo<=true_min<=hi and checked["length"]<=profile_min
    trap=[[[0,1],[0,2]],[[0,0],[0,0]]]
    assert brute(trap)==(3,3)
    assert verify(trap,solve(trap),2)["decision"]=="excluded"
    # A merger can be needed for a compatible thirty-list on the public panel sizes.
    good=[[[0,0] for _ in range(n)] for n in SIZES]
    good[5]=[[0,1] for _ in range(22)]
    good[3]=[[0,0] for _ in range(10)]+[[0]*3 for _ in range(8)]
    def case(p,**kw):
        tic=process_time()
        cert=solve(p,**kw)
        encode=json.dumps(cert).encode()
        out=verify(p,json.loads(encode))
        return out|dict(cpu_seconds=process_time()-tic,certificate_bytes=len(encode),
                        identity=cert["identity_profile_floor"],branches=cert["tree"] is not None),cert
    results={}
    results["needs_merge"],wc=case(good)
    assert results["needs_merge"]["clear_slot_interval"]==[30,30] and wc["identity_profile_floor"]==43
    bad=deepcopy(good);bad[3]=[[0]*3 for _ in range(18)]
    results["length_obstruction"],_=case(bad)
    assert results["length_obstruction"]["length"]==40
    # Same length for every entry, but no pair can collapse all these distinct pairs.
    bad=deepcopy(good);bad[5]=[[2*i,2*i+1] for i in range(22)];bad[3]=[[0,0] for _ in range(18)]
    results["consistent_pair_obstruction"],_=case(bad)
    assert results["consistent_pair_obstruction"]["profile_interval"]==[39,39]
    rng=Random(265301)
    diverse=[dense([rng.choices(range(14),k=rng.randint(3,7)) for _ in range(n)]) for n in SIZES]
    results["diverse"],proof=case(diverse)
    results["interrupted"],cut=case(diverse,splits=0,branches=0)
    # Compare partial and tighter bounds even when both fall on the same side of 30.
    assert cut["profile_lower"]<=proof["profile_lower"]<=proof["profile_upper"]
    rng=Random(662)
    branched=[dense([rng.choices(range(4),k=3) for _ in range(4)]) for _ in range(3)]
    partial=verify(branched,solve(branched,splits=0),cap=4)
    final=verify(branched,solve(branched),cap=4)
    assert partial["profile_interval"]==[4,5] and final["profile_interval"]==[5,5]
    assert final["decision"]=="excluded"
    results["branch_improvement"]=[partial,final]
    # All captions share a profile; opaque cross-caption consistency may still cost slots.
    unresolved=[[[0,0] for _ in range(22)],[[i,i] for i in range(18)]]
    results["unresolved"],_=case(unresolved,splits=0,branches=0)
    assert results["unresolved"]["decision"]=="unresolved"
    def rejects(p,c):
        try:verify(p,c)
        except (AssertionError,ValueError,KeyError):return
        raise AssertionError("invalid certificate admitted")
    fake=deepcopy(wc);fake["profile_lower"]+=1;rejects(good,fake)
    fake=deepcopy(wc);fake["construction"]["items"].pop();rejects(good,fake)
    fake=deepcopy(wc);del fake["tree"];rejects(good,fake)
    fake=deepcopy(proof);fake["construction"]["maps"][0]=[0]*len(fake["construction"]["maps"][0]);rejects(diverse,fake)
    if proof["tree"] is not None:
        fake=deepcopy(proof);fake["tree"][1]["9999999"]=None;rejects(diverse,fake)
    from tools.one_merge_release import execute, encode, digest
    with TemporaryDirectory(dir=".") as folder:
        root=Path(folder)
        raw=encode(good)
        producer=execute(root,"producer",raw,digest(raw),sorted(SIZES))
        (root/"producer.json").write_bytes(encode(producer))
        assert execute(root,"audit",raw,digest(raw),sorted(SIZES))==producer
        try:execute(root,"audit",raw+b" ",digest(raw),sorted(SIZES))
        except AssertionError:pass
        else:raise AssertionError("unbound input passed")
    return dict(exhaustive=len(small)**2,independent_caption_trap=3,
                cases=results,total_cpu=process_time()-t)


if __name__=="__main__":
    print(json.dumps(main(),sort_keys=True))
