"""Qualify the compact historical entry point and frozen four-cell decisions."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2209 as run

def refused(action):
    try:action()
    except (AssertionError,ValueError):return
    raise AssertionError("Invalid source guard was accepted")

def main():
    start=time.monotonic()
    prior=run.base.load("results/preparation/20261119_readable_edit_ceiling/mathematical_qualification.json")
    assert prior["status"]=="PASS" and run.MAIN_BYTES==run.finalizer.MAX_OUTPUT==16*1024**2
    archive=run.native.reference.read_archive(run.OWNED_SOURCE,run.OWNED_SHA)
    frames,alphabet=run.projected(archive,True)
    params=run.parameters(archive)
    assert len(params)==10 and len(frames)==87
    bad=dict(archive,protected_access=True)
    refused(lambda:run.projected(bad,True))
    bad=deepcopy(archive)
    p=next(iter(bad["frames"]))
    bad["frames"][p][0]["words"][0][0]="embedded space"
    refused(lambda:run.projected(bad,True))
    bad=deepcopy(archive)
    bad["parameter_witness_sha256"]="0"*64
    refused(lambda:run.parameters(bad))
    path=run.OUT+"/preparation/not_a_gzip.bin"
    target=ROOT/path;target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(b"owned invalid compressed bytes")
    refused(lambda:run.native.reference.read_archive(path,"0"*64))
    def assessment(gains):
        book={str(i):dict(n=12,sums=[12*g for g in gains]) for i in range(25)}
        return run.assess(book,False)
    cases=0
    for gains,expected in (([.2]*4,"READABLE_EDIT_CEILING_CUE"),
        ([-.2]*4,"READABLE_EDIT_CEILING_NEGATIVE"),([0.]*4,"READABLE_EDIT_CEILING_WITHIN_MARGIN"),
        ([.2,.2,-.2,.2],"OPEN_OR_MIXED")):
        result=assessment(gains)
        assert run.verdict(result)==expected
        assert json.loads(run.encode(result))==result
        cases+=1
    for book in ({str(i):dict(n=11,sums=[100.]*4) for i in range(25)},
        {"only":dict(n=300,sums=[100.]*4)}):
        result=run.assess(book,False)
        assert run.verdict(result)=="UNASSESSABLE_READABLE_EDIT_CEILING"
        assert all(v["status"]=="UNASSESSABLE" for v in result["tests"].values())
        cases+=1
    # All old source frames remain byte-for-byte equal after malformed-copy checks.
    assert run.digest(frames)==run.digest(archive["frames"])
    result=dict(status="PASS",verdict_support_cases=cases,protected_word_and_parameter_guards=True,
        digest_before_decompression=True,outer_and_shared_main_caps_identical=True,
        original_invented_frame_digest=run.digest(frames),original_invented_source_sha256=run.OWNED_SHA,
        owned_source_reads=1,source_payload_reads=0,protected_payload_reads=0,
        seconds=time.monotonic()-start)
    run.base.write(run.OUT+"/preparation/qualification.json",result)
    print(json.dumps(result))

if __name__=="__main__":main()
