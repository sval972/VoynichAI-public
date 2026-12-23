"""Candidate execution for invented B3 profiles only. It changes one pure computation."""
from collections import OrderedDict
from contextlib import contextmanager, nullcontext
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import process_time
from unittest.mock import patch

from tools import b3_full_fixture, b3_review_resource_check, phase1_whole_work_reader as reader
from tools.b3_r02_transport import execute_pass, runtime
from tools.monitored_study_pass import run
from tools.phase1_b3_custody import FAMILIES, PANELS, arms, issue, selected_bank, store
from tools.phase1_b3_offers import train

ROOT = Path("tmp/b3_centroid_candidate_01")
PRIOR = Path("tmp/b3_r02_full_02")
PURE = reader.centroid


class ReferenceCentroids:
    def __init__(self):
        self.allowed = {}
        self.cache = OrderedDict()
        self.keys = self.hits = self.misses = 0

    def admit(self, rows, profiles):
        for sig in {r["sig"] for r in rows if r["stage"]=="reference"}:
            for versions in profiles[sig]["profiles"].values():
                for v in versions.values():
                    self.allowed[id(v)] = v

    def __call__(self, rows):
        # Strong references in allowed prevent ID recycling. Per-process reference
        # data are static; omission arrays and query profiles never enter the key.
        key = tuple(id(r) for r in rows)
        assert all(self.allowed.get(i) is r for i,r in zip(key,rows,strict=True))
        if key in self.cache:
            self.hits += 1
            self.cache.move_to_end(key)
            return self.cache[key][0]
        self.misses += 1
        result = PURE(rows)
        size = 1 if result is None else sum(len(v) if isinstance(v,dict) else 1 for v in result.values())
        if size <= 200000:
            while len(self.cache)>=128 or self.keys+size>200000:
                _,(_,old) = self.cache.popitem(last=False)
                self.keys -= old
            self.cache[key] = (result,size)
            self.keys += size
        return result


def fixture_check():
    data=b3_full_fixture.inputs()
    memo=ReferenceCentroids()
    memo.admit(*data[:2])
    a,b=list(memo.allowed.values())[:2]
    for rows in ([a,b],[b,a],[a],[a,a],[a,b]):
        assert memo(rows)==PURE(rows)
    assert memo.hits==1 and memo.misses==4
    # Missing fitting measurement, without mutating any admitted reference.
    missing={**a,"statistics":{**a["statistics"],"1":None}}
    memo.allowed[id(missing)]=missing
    assert memo([missing]) is None and memo([missing]) is None


def subset():
    fixture_check()
    start=process_time()
    rows,profiles,_=b3_review_resource_check.inputs()
    load=process_time()-start
    memo=ReferenceCentroids()
    memo.admit(rows,profiles)
    measurements={}
    for w in ("IT","ZL"):
        for method in ("fixed","fitted"):
            for reduced in (False,True):
                arm,panel=("true_absent","reduced") if reduced else ("full","full")
                queryrow=next(r for r in rows if r["stage"]=="challenge" and r["family"]=="naibbe" and r["index"]==0)
                roster=arms("naibbe",0,queryrow["work"])[arm]
                bank,cal=selected_bank(rows,profiles,method,roster,w,"joint")
                query=profiles[queryrow["sig"]]["profiles"][w]["joint"]
                records={}
                for variant in ("original","candidate"):
                    with patch.object(reader,"centroid",memo) if variant=="candidate" else nullcontext():
                        t=process_time()
                        model=train(bank,cal,w,PANELS[panel])
                        fit_time=process_time()-t
                        assert "fault" not in model
                        t=process_time()
                        calls=[issue(query,bank,model,w,panel,b"invented-subset-only",str(j)) for j in range(8)]
                        call_time=(process_time()-t)/8
                        records[variant]=(model,calls)
                        measurements.setdefault(f"{w}/{method}/{panel}",{})[variant]=[fit_time,call_time]
                assert records["original"]==records["candidate"]
    # Weight two masks and two reader methods equally, take larger of the sampled
    # full/present and reduced/absent costs for each. Reserve 45 s for disk and audit-independent overhead.
    def project(v):
        total=load+45
        for w in ("IT","ZL"):
            for method in ("fixed","fitted"):
                cells=[measurements[f"{w}/{method}/{panel}"][v] for panel in ("full","reduced")]
                total+=28*max(c[0] for c in cells)+1520*max(c[1] for c in cells)
        return total
    return dict(times=measurements,original_projection=project("original"),candidate_projection=project("candidate"),
                ceiling=824,cache_hits=memo.hits,cache_misses=memo.misses,cache_keys=memo.keys,
                load_seconds=load,parity=True)


def full(kind,mode):
    assert kind in ("small","large") and mode in ("score","audit")
    folder=ROOT/kind
    folder.mkdir(exist_ok=True)
    if mode=="score":
        sealed=folder/"sealed"
        sealed.mkdir(exist_ok=True)
        # Same test-only salt as the prior completed small fixture, including absent offers.
        with (sealed/"handle_salt.bin").open("xb") as f:
            f.write((PRIOR/"sealed/handle_salt.bin").read_bytes())
    memo=ReferenceCentroids()
    def load():
        data=(b3_full_fixture.inputs if kind=="small" else b3_review_resource_check.inputs)()
        if mode=="score":
            memo.admit(*data[:2])
        return data
    with patch.object(reader,"centroid",memo) if mode=="score" else nullcontext():
        execute_pass(folder,mode,load,True)
    names=["inventory.json","sealed/calls.json","sealed/bridge.json","sealed/commitment.json","scored.json"]
    if mode=="audit":
        names.append("audited.json")
    digests={}
    for name in names:
        data=(folder/name).read_bytes()
        if kind=="small":
            assert data==(PRIOR/name).read_bytes(),name
        digests[name]=sha256(data).hexdigest()
    store(folder/(mode+"_check.json"),dict(digests=digests,cache_hits=memo.hits,cache_misses=memo.misses,
                                          cache_keys=memo.keys,byte_parity=(True if kind=="small" else None)))


if __name__=="__main__":
    runtime()
    ROOT.mkdir(exist_ok=True)
    b3_review_resource_check.verify()
    if sys.argv[1:] == ["subset"]:
        run(ROOT,"subset",subset,cpu_cap=180)
    else:
        full(*sys.argv[1:])
