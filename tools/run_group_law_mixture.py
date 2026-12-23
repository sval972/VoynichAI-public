"""Guarded comparison of two existing held-group laws and original synthetic outputs."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import argparse, gzip, json, subprocess, sys, time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics import group_law_archive as study
from tools.profile_cell_runner import install_guard,resolved
from tools.productive_profile_runner import compare
from tools import run_indel_partners as resource

OWN="results/preparation/20261123_group_law_mixture/rehearsal"
SPEC="data/metadata/E2259_registration.json"
PARENT=["results/E2235/producer.json.gz","results/E2258/producer_output.json.gz","results/E2258/producer_generated.jsonl.gz"]
H=["a2e182c21509f4b2a54a88e6207d5b0f164f90833b4d0b5d3e90a81d9e5074d0","fb6691e6c85500e36064b183abd1dd710d21a6c29de7453301a6dc760179b160","557f797318e754936fc5d02bbc2279fa7f2736f87f433bc22af65e260fa682c6"]
META=["data/metadata/folio_split.json","data/metadata/E005_development_folds.json"]
PAGEDIR="results/E2235/generation/producer/"
def dump(p,obj):
    with p.open("xb") as f:f.write(study.encode(obj))


def run(phase,spec_path,freeze,owned=False):
    start=time.monotonic()
    assert spec_path==(OWN+"/spec.json" if owned else SPEC)
    sb=resolved(spec_path).read_bytes();s=json.loads(sb)
    if owned:
        assert freeze=="invented" and s["out"]==OWN+"/output"
        assert all(p.startswith(OWN+"/") for p in s["parents"]+s["meta"])
        assert s["page_prefix"]==OWN+"/generation/" and not set(H)&set(s["hashes"])
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        assert subprocess.check_output(["git","show",freeze+":"+spec_path])==sb
        assert (s["out"],s["parents"],s["hashes"],s["meta"],s["page_prefix"])==("results/E2259",PARENT,H,META,PAGEDIR)
    out=resolved(s["out"]);out.mkdir(parents=True,exist_ok=True)
    paths=set();checking=set();install_guard(spec_path,out,paths,checking)
    for p,h in s["bindings"].items():
        x=resolved(p);checking.add(x)
        try:assert sha256(x.read_bytes()).hexdigest()==h,p
        finally:checking.remove(x)
    assert not list(out.glob("*failure.json"))
    audit=phase=="auditor"
    prior=json.loads((out/"producer_receipt.json").read_bytes()) if audit else None
    if prior:assert prior["freeze"]==freeze and prior["status"]=="PASS"
    dump(out/(phase+"_started.json"),dict(phase=phase,freeze=freeze))
    seen=set();peak=0
    try:
        with (out/(phase+"_admissions.jsonl")).open("xb") as journal,(out/(phase+"_progress.jsonl")).open("xb") as log:
            def record(*words):
                nonlocal peak
                peak=max(peak,resource.parent.local.previous.working_set())
                assert peak<768*1024**2 and time.monotonic()-start<900
                log.write(study.encode(words)+b"\n");log.flush()
            def read(p,hashcode,role,decoded=False):
                assert p not in seen
                seen.add(p);journal.write(study.encode([role,p,hashcode])+b"\n");journal.flush()
                x=resolved(p);paths.add(x)
                try:raw=x.read_bytes()
                finally:paths.remove(x)
                if decoded:raw=gzip.decompress(raw)
                assert len(raw)<64*1024**2 and sha256(raw).hexdigest()==hashcode,p
                return raw
            layout=[json.loads(read(p,h,"LAYOUT")) for p,h in zip(s["meta"],s["meta_hashes"],strict=True)]
            p,e=[json.loads(gzip.decompress(read(k,h,"DERIVED_COMPOSITE"))) for k,h in zip(s["parents"][:2],s["hashes"][:2],strict=True)]
            groups=study.reconcile(p,e,layout[0],layout[1]["folds"],owned)
            raw=read(s["parents"][2],s["hashes"][2],"SYNTHETIC_ALL_ROWS",True)
            edits=defaultdict(dict);exposures=set()
            for line in raw.splitlines():
                t=json.loads(line);v,g,m,j=[t[k] for k in ("view","group","model","cohort")]
                key=(v,g,m,j)
                assert (v,g) in groups and m in ("LEX","EDIT","RETURN") and 0<=j<19 and key not in exposures
                exposures.add(key)
                if m=="EDIT":edits[v,g][j]=t["records"]
            assert len(exposures)==5016
            del raw
            result={}
            for v in study.VIEWS:
                book={}
                for view,g in sorted(groups):
                    if v!=view:continue
                    def fetch(j,a):
                        key=f"{v}/{g}/PAGE/{j}"
                        path=s["page_prefix"]+key+".json.gz"
                        assert a["output"]["key"]==key and a["output"]["sha256"]==s["pages"][path]
                        return json.loads(gzip.decompress(read(path,s["pages"][path],"SYNTHETIC_PAGE")))
                    book[g]=study.group_result(*groups[v,g],p["views"][v]["book"][g],e["views"][v]["ledger"][g],edits[v,g],fetch,audit)
                    record(v,g,book[g])
                result[v]=dict(book=book,assessment=study.assess(book,audit))
                record(v,"assessment",result[v]["assessment"]["robust_status"])
            assert len(seen)==1677
            tags=[r["assessment"]["robust_status"] for r in result.values()]
            if all(a["common"]=="ATTAINABLE" for a in tags):decision="COMMON_MEANS_ATTAINABLE"
            elif all(a["group"]=="EXCLUDED" for a in tags):decision="GROUP_MEANS_EXCLUDED"
            elif all(a=={"group":"ATTAINABLE","common":"EXCLUDED"} for a in tags):decision="GROUP_SPECIFIC_REQUIRED"
            else:decision="OPEN_OR_MIXED"
            outdata=dict(views=result,outcome=decision)
            payload=gzip.compress(study.encode(outdata),mtime=0);assert len(payload)<64*1024**2
            with (out/(phase+"_output.json.gz")).open("xb") as f:f.write(payload)
            digest=sha256(payload).hexdigest();delta=None
            if prior:
                old=(out/"producer_output.json.gz").read_bytes();assert sha256(old).hexdigest()==prior["sha256"]
                old=json.loads(gzip.decompress(old))
                # Optimal separating directions and weights can be nonunique.
                # Individual primal/dual witnesses were verified against their input
                # by each solver. Compare all result counts, intervals and extrema.
                for obj in (old,outdata):
                    for a in obj["views"].values():
                        for cases in a["assessment"]["geometry"].values():
                            for row in cases.values():
                                for k in ("weights","support_direction","residual"):row.pop(k)
                delta=compare(old,json.loads(study.encode(outdata)))
            record("complete",decision)
            receipt=dict(status="PASS",freeze=freeze,original_reads=len(seen),sha256=digest,outcome=decision,
                         peak_bytes=peak,seconds=time.monotonic()-start,maximum_difference=delta)
            dump(out/(phase+"_receipt.json"),receipt);print(receipt,flush=True)
    except BaseException as exc:
        dump(out/(phase+"_original_failure.json"),dict(error=repr(exc),exposures=len(seen)))
        raise


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("phase",choices=("producer","auditor"));ap.add_argument("--spec",required=True)
    ap.add_argument("--freeze",required=True);ap.add_argument("--owned",action="store_true");a=ap.parse_args()
    run(a.phase,a.spec,a.freeze,a.owned)
