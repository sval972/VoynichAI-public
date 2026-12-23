"""Transport noninitial complete-word length and spelling gains on standing reused EVA."""

from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from tools import E1976 as train_study
from tools import E1937 as projection

complete=train_study.complete
base,page,encode,markers=train_study.base,train_study.page,train_study.encode,train_study.markers
full,half,parity=train_study.full,train_study.half,train_study.parity
adapter,scope,setup,TAG=projection.adapter,projection.scope,projection.setup,projection.TAG
SOURCE,VIEWS=train_study.SOURCE,train_study.VIEWS
GRANT=projection.GRANT
OUT="results/E1977"
REG="data/metadata/E1977_registration.json"
AUTH="data/metadata/E1977_standing_authority_application.json"
PROTOCOL="experiments/E1977_REUSED_NONINITIAL_HIDDEN_WIDTH_PROTOCOL.md"
NEXT="experiments/20261116_POST_E1977_PRESELECTED_TRAIN.md"
CODE="tools/E1977.py"
PACKET="noninitial_complete_word_hidden_width_transport_v1"
TRAIN_GATE="data/metadata/E1976_closure.json"


def fit_models(lines,audit):
    models={}
    receipts={}
    for v in VIEWS:
        slots=[]
        for l,(_,_,words) in sorted(lines[v].items()):
            if audit:
                projected=list(half.span(l,["a",*words]))[1:]
                assert projected==list(projection.tail_slots(l,words))
            else:
                projected=list(projection.tail_slots(l,words))
            slots.extend(projected)
        models[v]=complete.WidthFit(slots)
        word_digests=[sha256(w.encode()).hexdigest() for w in sorted(models[v].familiar)]
        receipts[v]=dict(lines=len(lines[v]),slots=len(slots),known_types=len(word_digests),
                         known_types_sha256=sha256(encode(word_digests)).hexdigest())
    return models,receipts


def measure(lines,fits,audit,budget,checkpoint):
    views={}
    for v in VIEWS:
        groups=defaultdict(lambda:defaultdict(list))
        for l,(g,p,words) in sorted(lines[v].items()):
            if audit:
                slots=list(half.span(l,["a",*words]))[1:]
            else:
                slots=list(projection.tail_slots(l,words))
            groups[g][p].extend(slots)
        ledger={}
        for g,book in sorted(groups.items()):
            budget()
            ledger[g]={p:complete.page_result(r,fits[v],audit) for p,r in book.items()}
            checkpoint(dict(stage="REUSED_COMPLETE_WIDTH_HELD_GROUP",view=v,group=g,pages=len(book),role=TAG))
        flat={g:full.all_parts(b) for g,b in ledger.items()}
        support={}
        for i,k in enumerate(("WIDTH","SPELLING")):
            numbers=[sum(p["active"][i] for p in rows) for rows in flat.values()]
            n,ng=sum(numbers),sum(p>0 for p in numbers)
            support[k]=dict(slots=n,groups=ng,passes=n>=200 and ng>=12)
        views[v]=dict(ledger=ledger,support=support)
    prefix="REUSED_NONINITIAL_HIDDEN_WIDTH_"
    if not all(x["passes"] for v in views.values() for x in v["support"].values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views)
    for i,v in enumerate(VIEWS):
        a=views[v]
        a["comparison"]=complete.compare({g:full.all_parts(book) for g,book in a["ledger"].items()},
                                         1977000+100*i,audit)
    effects=[v["comparison"] for v in views.values()]
    w=all(p["score"]["WIDTH"]["positive"] for p in effects)
    s=all(p["score"]["SPELLING"]["positive"] for p in effects)
    rates=all(p["rate_residual"]["BOTH_LOCAL"]["equivalent"] for p in effects)
    verdict=("JOINT" if w and s and rates else "BOTH_SCORE_COMPONENTS" if w and s else
             "WIDTH_SCORE" if w else "SPELLING_SCORE" if s else "OPEN")
    return dict(outcome=prefix+verdict,views=views)


def run_once(protected,train,grant,split,folds,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned,role=TAG))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<600,"RESOURCE_CAP"
    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress, (
                ROOT/out/f"{phase}_source_journal.jsonl").open("xb") as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<2*1024**2
            def mark(p,digest,role):
                assert p not in consumed
                journal.write(encode(dict(path=p,sha256=digest,role=role)))
                journal.flush()
                consumed.append(p)
            p,h=next(iter(train.items()))
            mark(p,h,"DERIVED_TRAIN")
            lines,policy=projection.train_source(markers.edits.read_archive(p,h,True),grant,split,folds,
                                                 audit,budget,owned)
            models,receipts=fit_models(lines,audit)
            for v,q in receipts.items():
                checkpoint(dict(stage="FIT_BEFORE_REUSED_INPUT",view=v,**q))
            def read(v):
                p,digest=protected[v]
                mark(p,digest,TAG)
                return scope.transport.read_once(p,digest)
            lines,identities=projection.projected_validation(read,grant,split,audit,budget,checkpoint,owned)
            result=measure(lines,models,audit,budget,checkpoint)
            result.update(role=TAG,train_fit=receipts,source_policy_counts=policy,
                          validation_projection=identities,independent_confirmation=False)
        budget()
        assert len(encode(result))<4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as e:
        base.write(f"{out}/{phase}_original_failure.json",dict(freeze=freeze,error_type=type(e).__name__,
                   error=str(e),consumed=consumed,role=TAG,remaining_passes_retired=True,
                   elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(protected_payload_reads=0,source_payload_reads=0))
    try:
        projection.qualify()
        train_study.qualify()
        native=out+"/invented_train.jsonl.gz"
        with gzip.open(ROOT/native,"xb") as f:
            for row,split,folds in train_study.fixture():
                f.write(encode(row))
        g=[f"f{400+i}" for i in range(17)]
        pages=[x+face for x in g for face in ("r","v")]
        grant=dict(groups=g,pages=pages)
        for a in g:
            split[a]=dict(split="validation",pages=[a+"r",a+"v"])
        sources={}
        for v in VIEWS:
            p=out+"/invented_"+v+".jsonl.gz"
            with gzip.open(ROOT/p,"xb") as stream:
                row=0
                for i,folio in enumerate(pages):
                    word="aabaaa"+"e"*(i%3)
                    for line in range(1,9):
                        for j in range(1,13):
                            entry=dict(source_index=row,locus=f"{folio}.{line}",index=j,page=folio,
                              group=folio[:-1],base=list(word),role="UNUSED",q=False,y="UNUSED",
                              excluded=False,analysis_role="validation")
                            stream.write(json.dumps(entry,separators=(",",":")).encode()+b"\n")
                        row+=1
            sources[v]=p,base.sha(p)
        outside=b'{"source_index":1,"locus":"f999r.1","index":1,"page":"f999r","group":"outside","base":INVALID}\n'
        for audit in (False,True):
            try:
                adapter.ledger(outside,grant,split,audit)
            except (AssertionError,ValueError) as e:
                assert not isinstance(e,json.JSONDecodeError)
            else:
                raise AssertionError("outside source parsed")
            receipt=run_once(sources,{native:base.sha(native)},grant,split,folds,out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS" and len(receipt["sources_consumed"])==3
        result=base.readgz(out+"/producer.json.gz")
        assert all(u["passes"] for v in result["views"].values() for u in v["support"].values())
        assert all(v["comparison"]["score"]["WIDTH"]["positive"] for v in result["views"].values())
    except BaseException as e:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(e).__name__,error=str(e),
                   protected_payload_reads=0,source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["standing scope and pass refusals","scope before spelling",
          "independent original role projection","frozen train models before reused scoring",
          "three invented sources and both exact phases"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    reg,grant,auth=base.load(REG),base.load(GRANT),base.load(AUTH)
    scope.check_scope(reg,grant,auth)
    assert reg["role"]==auth["role"]==TAG and reg["train_sources"]==SOURCE
    assert reg["projection"]==auth["projection"]==PACKET
    assert auth["question_item_id"]==grant["question_item_id"]
    for p,k in ((REG,"registration_sha256"),(GRANT,"standing_grant_sha256"),
                (CODE,"code_sha256"),(PROTOCOL,"protocol_sha256"),(NEXT,"preselected_train_sha256"),
                (TRAIN_GATE,"positive_train_gate_sha256")):
        assert auth[k]==base.sha(p)
    assert not (set(reg["bindings"]) & (set(SOURCE)|set(grant["sources"])))
    assert all(base.sha(p)==d for p,d in reg["bindings"].items())
    gate=base.load(TRAIN_GATE)
    assert gate["status"]=="CLOSED" and gate["audit"]=="PASS" and gate["transport_consideration"] is True
    assert gate["protected_passes"]==0 and gate["sources"]==SOURCE
    assert base.load(reg["qualification"])["status"]=="PASS"
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,AUTH,PROTOCOL,CODE,NEXT):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS")
        return
    split,folds=setup.layout_metadata()
    assert all(split[g]["split"]=="validation" and set(split[g]["pages"])>={g+"r",g+"v"} for g in grant["groups"])
    protected={v:(scope.val_path(v),grant["sources"][scope.val_path(v)]) for v in VIEWS}
    print(json.dumps(run_once(protected,SOURCE,grant,split,folds,OUT,"--audit" in sys.argv,freeze)))


if __name__=="__main__":
    main()
