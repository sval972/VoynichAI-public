"""Compare coherent source identity with matched local redraws at a common ROW law."""
from collections import defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
from random import Random
import json,subprocess,sys,time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2201 as previous
from tools import E2202_source as local

reference=previous.previous
core=reference.previous
base,page,encode=previous.base,previous.page,previous.encode
SOURCE={"results/E2201/recovery_v1/producer.json.gz":"2c5c861621247c482882f47f1659f828f48cd16335071b6ef62102532cb6c4b4"}
OUT="results/E2202"
REG="data/metadata/E2202_registration.json"
CODE="tools/E2202.py"
PROTOCOL="experiments/E2202_COHERENT_LOCAL_SOURCE_PROTOCOL.md"
HARD_SECONDS=750
VIEWS=previous.VIEWS
MODELS=("FRESH","ROW","LOCAL","HYBRID")
GENERATORS=("ROW","LOCAL","HYBRID")
PANELS=previous.PANELS+("FULL",)
CONTRASTS=(("HYBRID_LOCAL",3,2),("LOCAL_ROW",2,1),("HYBRID_ROW",3,1))

def compare(a,b):
    return page.finalize.__globals__["common"].lifecycle.comparelib.strict_compare(a,b)[0]

def generation(records,law,stock,params,seed,audit,budget):
    pages=defaultdict(list)
    for record in records:
        pages[record["page"]].append(record)
    result={}
    for mi,model in enumerate(GENERATORS):
        cohorts=[]
        for draw in range(19):
            output=[]
            texts=[]
            for pi,(p,members) in enumerate(sorted(pages.items())):
                rng=Random(seed+1000000*mi+10000*pi+draw)
                learned=reference.models.AdaptiveRows(law,audit)
                pool=[]
                here=[]
                for record in members:
                    length=len(record["text"])
                    if model=="LOCAL":
                        text=local.draw_local(length,pool,law,learned,params["onset"],params["persistence"],rng,audit)
                    else:
                        text=reference.models.draw_adaptive(length,pool if model=="HYBRID" else [],law,learned,
                            params["onset"],params["persistence"],rng,audit)
                    assert len(text)==length
                    here.append(text)
                    texts.append(text)
                    pool=reference.models.spans.extend_pool(pool,text)
                    budget()
                output.append([p,here])
            cohorts.append(dict(sha256=previous.digest(output),moments=core.moments(texts,stock)))
        result[model]=cohorts
    return dict(seed=seed,models=result)

def replace_source_scores(book,records,law,params,audit,budget):
    """Retain qualified word accounting while replacing only the source-control column."""
    lookup=defaultdict(list)
    for entry in book["word_ledger"]:
        lookup[entry["page"],entry["locus"]].append(entry)
    pages=defaultdict(list)
    for record in records:
        pages[record["page"]].append(record)
    full=0.
    prefix_error=0.
    for _,members in sorted(pages.items()):
        rows=reference.models.AdaptiveRows(law,audit)
        pool=[]
        for record in members:
            text=record["text"]
            q=rows.path(text)
            scores=local.filter_local(text,q,pool,params["onset"],params["persistence"],audit)
            coherent,_=core.span.filter_line(text,q,pool,law.alphabet,params["onset"],params["persistence"],False,audit)
            prefix_error=max(prefix_error,float(np.max(np.abs(scores[:3]-coherent[:3]))))
            full+=fsum(scores)
            for entry in lookup[record["page"],record["locus"]]:
                offset,stop=entry["offset"],entry["stop"]
                values=dict(block=fsum(scores[offset:stop]),first=float(scores[offset]),remainder=fsum(scores[offset+1:stop]))
                panels=[entry["panel"]]+([] if entry["final"] else ["ALL_NONFINAL"])
                for kind,value in values.items():
                    delta=value-entry[kind][2]
                    for panel in panels:
                        book["panels"][panel][kind][2]+=delta
                    entry[kind][2]=value
            pool=reference.models.spans.extend_pool(pool,text)
            budget()
    assert prefix_error<1e-10
    book["full"][2]=full
    for panel in previous.PANELS:
        entries=[e for e in book["word_ledger"] if e["panel"]==panel or panel=="ALL_NONFINAL" and not e["final"]]
        book["panels"][panel]["responsive"]=sum(abs(e["remainder"][3]-e["remainder"][2])>1e-10 for e in entries)
    book["panels"]["FULL"]=dict(n=book["symbols"],remainder=book["full"],responsive=0)
    book["record_first_three_prefix_maximum_error"]=prefix_error
    return book

def assess(book,panel,vi,audit):
    cells={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    n=sum(r["n"] for r in cells.values())
    responsive=sum(r["responsive"] for r in cells.values())
    responsive_groups=sum(r["responsive"]>0 for r in cells.values())
    ready=n>=150 and len(cells)>=20
    if panel==PANELS[0]:
        ready=ready and responsive>=100 and responsive_groups>=20
    tests={}
    for ci,(name,a,b) in enumerate(CONTRASTS):
        values={g:(r["remainder"][a]-r["remainder"][b])/r["n"] for g,r in cells.items()}
        tests[name]=core.joint.memory.infer(values,2202000+1000*vi+100*PANELS.index(panel)+ci,
            audit,.005 if panel=="FULL" else .02) if ready else dict(status="UNASSESSABLE")
    return dict(support=dict(n=n,groups=len(cells),responsive=responsive,responsive_groups=responsive_groups,passes=ready),tests=tests)

def generation_summary(book):
    actual=np.mean([core.moment_rates(r["observed"]) for _,r in sorted(book.items())],axis=0)
    result={}
    for model in GENERATORS:
        draws=np.array([np.mean([core.moment_rates(r["generation"]["models"][model][k]["moments"])
            for _,r in sorted(book.items())],axis=0) for k in range(19)])
        tests={}
        for j,(name,margin) in enumerate(zip(core.METRICS,core.TOLERANCES,strict=True)):
            lo,hi,mean=float(draws[:,j].min()),float(draws[:,j].max()),float(draws[:,j].mean())
            tests[name]=dict(actual=float(actual[j]),mean=mean,range=[lo,hi],margin=margin,
                passes=bool(lo<=actual[j]<=hi and abs(mean-actual[j])<=margin))
        result[model]=dict(joint=all(t["passes"] for t in tests.values()),tests=tests)
    return result

def verdict(views):
    panels=[v["panels"][PANELS[0]] for v in views.values()]
    if not all(p["support"]["passes"] for p in panels):
        return "UNASSESSABLE_SOURCE_COHERENCE"
    statuses=[p["tests"]["HYBRID_LOCAL"]["status"] for p in panels]
    if statuses==["POSITIVE"]*2:
        return "LONGER_SOURCE_COHERENCE_INCREMENT"
    if statuses==["NEGATIVE"]*2:
        return "LOCAL_SOURCE_PREFERRED"
    if statuses==["EQUIVALENT"]*2:
        return "SOURCE_COHERENCE_WITHIN_MARGIN"
    return "OPEN_OR_MIXED"

def evaluate(archive,split,folds,audit,budget,checkpoint,owned):
    frames=reference.projected(archive,split,folds,owned)
    views,tables={},{}
    for vi,view in enumerate(VIEWS):
        records=frames[view]
        laws,info,tables[view]=reference.spatial.fitted(records,view,audit,budget)
        groups=defaultdict(list)
        for record in records:
            groups[record["group"]].append(record)
        book={}
        maximum=0.
        for gi,(g,members) in enumerate(sorted(groups.items())):
            fold=members[0]["fold"]
            assert g in info[str(fold)]["held"] and g not in info[str(fold)]["train"]
            law,stock,params=laws[fold]
            old=previous.group_record(members,law,stock,params,audit,budget)
            maximum=max(maximum,compare(old,archive["views"][view]["ledger"][g]))
            assert maximum<1e-9
            book[g]=replace_source_scores(old,members,law,params,audit,budget)
            book[g]["observed"]=core.moments([r["text"] for r in members],stock)
            book[g]["generation"]=generation(members,law,stock,params,
                220200000000+100000000000*vi+100000000*gi,audit,budget)
            checkpoint(dict(stage="SOURCE_COHERENCE_GROUP_COMPLETE",view=view,group=g,words=book[g]["words"]))
        panels={p:assess(book,p,vi,audit) for p in PANELS}
        expected=archive["views"][view]["panels"][PANELS[0]]
        current=panels[PANELS[0]]
        assert current["support"]["n"]==expected["support"]["n"] and current["support"]["groups"]==expected["support"]["groups"]
        if current["support"]["passes"] and expected["support"]["passes"]:
            a=current["tests"]["HYBRID_ROW"]["effect"]
            b=expected["tests"]["HYBRID_ROW"]["effect"]
            assert abs(a["mean"]-b["mean"])<1e-9 and max(abs(x-y) for x,y in zip(a["deletion"],b["deletion"],strict=True))<1e-9
        views[view]=dict(frames=records,fits=info,ledger=book,panels=panels,generation=generation_summary(book),
            predecessor_full_group_ledger_maximum_error=maximum)
    return dict(outcome=verdict(views),views=views,source_policy_counts=archive["source_policy_counts"],
        protected_access=False,source_role="DERIVED_E2201_ALL_TRAIN_FRAMES",
        predecessor_word_scores_decoded_and_used_for_integrity_only=True,
        parameter_witness_sha256=base.sha(reference.GATE)),tables

def run_once(path,expected,split,folds,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(out+"/"+phase+"_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        if peak>=768*1024**2 or time.monotonic()-start>=HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")
    try:
        with (ROOT/out/(phase+"_progress.jsonl")).open("xb") as stream:
            def checkpoint(row):
                stream.write(encode(row))
                stream.flush()
                assert stream.tell()<1024**2
                budget()
            base.write(out+"/"+phase+"_source_journal.json",dict(path=path,sha256=expected,
                role="OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2201_ALL_TRAIN_FRAMES"))
            consumed.append(path)
            result,tables=evaluate(reference.read_archive(path,expected),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<16*1024**2 and len(encode(tables))<8*1024**2
        base.write(out+"/"+phase+"_model_tables.json.gz",tables,True)
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(out+"/"+phase+"_original_failure.json",dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,
            seconds=time.monotonic()-start,peak_working_set_bytes=peak))
        raise

def fixture(out):
    path,expected,split,folds=reference.fixture(out)
    result,tables=previous.evaluate(reference.read_archive(path,expected),split,folds,False,lambda:None,lambda row:None,True)
    target=out+"/invented_predecessor.json.gz"
    base.write(target,result,True)
    return target,base.sha(target),split,folds

def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        assert base.load(OUT+"/preparation/pipeline_qualification.json")["status"]=="PASS"
        path,expected,split,folds=fixture(out)
        base.write(out+"/invented_layout.json",dict(split=split,folds=folds))
        run_once(path,expected,split,folds,out,False,"0"*40,True)
        core.joint.verify_producer_receipt(out,"0"*40,path)
        receipt=run_once(path,expected,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),
            source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,complete=receipt))
    print(out+"/qualification.json")

def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not set(SOURCE)&set(reg["bindings"])
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,CODE,PROTOCOL):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    audit="--audit" in sys.argv
    phase="auditor" if audit else "producer"
    assert not (ROOT/OUT/(phase+"_started.json")).exists()
    path,expected=next(iter(SOURCE.items()))
    if audit:
        core.joint.verify_producer_receipt(OUT,freeze,path)
    split,folds=reference.markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(path,expected,split,folds,OUT,audit,freeze)))

if __name__=="__main__":
    main()
