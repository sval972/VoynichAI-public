"""Joint generated-page adequacy of the frozen intact-record mixtures."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
from random import Random
import json,shutil,subprocess,sys,time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2204 as previous
reference,core=previous.reference,previous.core
base,page,encode=previous.base,previous.page,previous.encode
SOURCE={"results/E2204/producer.json.gz":"fc3ab1053467e7ee676a4511f0fef50a3803793fb212e777424f58a295173121"}
OWNED_SOURCE="results/E2204/owned/1795068442840472800/producer.json.gz"
OWNED_SHA="a97b550588ae016f76e547935068ea4084ecc9ae5151d9d0411e8721da3a81db"
OUT="results/E2205/recovery_v1"
REG="data/metadata/E2205_recovery_registration.json"
CODE="tools/E2205_recovery.py"
PROTOCOL="experiments/E2205_METADATA_RECOVERY_PROTOCOL.md"
HARD_SECONDS=750
VIEWS=previous.VIEWS
MODELS=("ROW","SYMMETRIC","PERMUTATION_MIX")
METRICS=core.METRICS+("ADJACENT_EXACT_PAIR",)
MARGINS=core.TOLERANCES+(.002,)

def digest(value):
    return sha256(encode(value)).hexdigest()

def moments(pages,stock,audit):
    result=list(core.moments([text for rows in pages.values() for text in rows],stock))
    opportunities=exact=0
    for rows in pages.values():
        for left,right in zip(rows,rows[1:]):
            a,b=left.split(),right.split()
            opportunities+=len(a)*len(b)
            if audit:
                exact+=sum(x==y for x in a for y in b)
            else:
                ca,cb=Counter(a),Counter(b)
                exact+=sum(n*cb[word] for word,n in ca.items())
    return result+[opportunities,exact]

def rates(counts):
    assert len(counts)==9 and 0<=counts[8]<=counts[7]
    return [*core.moment_rates(counts[:7]),counts[8]/counts[7] if counts[7] else 0.]

def generate(records,law,stock,params,prior_pages,seed,model,draw,audit,budget):
    pages=defaultdict(list)
    for record in records:pages[record["page"]].append(record)
    output=[]
    strings={}
    components=[]
    mi=MODELS.index(model)
    for pi,(p,members) in enumerate(sorted(pages.items())):
        rng=Random(seed+1000000*mi+10000*pi+draw)
        component=None if model=="ROW" else rng.randrange(2 if model=="SYMMETRIC" else 20)
        order=list(range(len(members))) if component is None else prior_pages[p]["orders"][component]
        assert sorted(order)==list(range(len(members)))
        learned=reference.models.AdaptiveRows(law,audit)
        pool=[]
        here=[None]*len(members)
        for ri in order:
            n=len(members[ri]["text"])
            if model=="ROW":
                text=reference.models.draw_adaptive(n,[],law,learned,params["onset"],params["persistence"],rng,audit)
            else:
                text=previous.previous.local.draw_local(n,pool,law,learned,
                    params["onset"],params["persistence"],rng,audit)
            assert len(text)==n
            here[ri]=text
            pool=reference.models.spans.extend_pool(pool,text)
            budget()
        components.append([p,component])
        output.append([p,[[row["locus"],text] for row,text in zip(members,here,strict=True)]])
        strings[p]=here
    return dict(sha256=digest(output),components=components,moments=moments(strings,stock,audit))

def group_record(records,law,stock,params,prior_pages,seed,audit,budget):
    pages=defaultdict(list)
    for record in records:pages[record["page"]].append(record["text"])
    observed=moments(pages,stock,audit)
    generated={model:[generate(records,law,stock,params,prior_pages,seed,model,draw,audit,budget)
        for draw in range(19)] for model in MODELS}
    return dict(records=len(records),adjacent_record_pairs=sum(len(rows)-1 for rows in pages.values()),
        observed=observed,prior_orders={p:r["orders"] for p,r in prior_pages.items()},
        seed=seed,generation=generated)

def assess(book):
    support=dict(adjacent_record_pairs=sum(r["adjacent_record_pairs"] for r in book.values()),
        cross_word_opportunities=sum(r["observed"][7] for r in book.values()),
        groups=sum(r["observed"][7]>0 for r in book.values()),total_groups=len(book))
    support["passes"]=support["adjacent_record_pairs"]>=100 and support["cross_word_opportunities"]>=1000 and support["groups"]>=20
    actual=np.mean([rates(r["observed"]) for _,r in sorted(book.items())],axis=0)
    models={}
    for model in MODELS:
        draws=np.array([np.mean([rates(r["generation"][model][j]["moments"])
            for _,r in sorted(book.items())],axis=0) for j in range(19)])
        tests={}
        for k,(name,margin) in enumerate(zip(METRICS,MARGINS,strict=True)):
            lo,hi,mean=float(draws[:,k].min()),float(draws[:,k].max()),float(draws[:,k].mean())
            tests[name]=dict(actual=float(actual[k]),mean=mean,range=[lo,hi],margin=margin,
                passes=bool(lo<=actual[k]<=hi and abs(mean-actual[k])<=margin))
        models[model]=dict(joint=all(t["passes"] for t in tests.values()),tests=tests)
    return dict(support=support,models=models)

def verdict(views):
    if not all(v["assessment"]["support"]["passes"] for v in views.values()):
        return "UNASSESSABLE_JOINT_RECURRENCE"
    symmetric=all(v["assessment"]["models"]["SYMMETRIC"]["joint"] for v in views.values())
    permutation=all(v["assessment"]["models"]["PERMUTATION_MIX"]["joint"] for v in views.values())
    return {(True,True):"BOTH_ORDER_MIXTURES_ADEQUATE",(False,True):"PERMUTATION_MIX_ADEQUATE",
        (True,False):"SYMMETRIC_ONLY_ADEQUATE",(False,False):"NEITHER_ORDER_MIXTURE_ADEQUATE"}[symmetric,permutation]

def predictive_guard(summary):
    return all(summary["tests"][key]["status"]=="POSITIVE" for key in ("SYMMETRIC_ROW","PERMUTATION_ROW"))

def evaluate(archive,split,folds,audit,budget,checkpoint,owned):
    frames=reference.projected(archive,split,folds,owned)
    views,tables={},{}
    for vi,view in enumerate(VIEWS):
        records=frames[view]
        laws,info,tables[view]=reference.spatial.fitted(records,view,audit,budget)
        assert info==archive["views"][view]["fits"]
        groups=defaultdict(list)
        for row in records:groups[row["group"]].append(row)
        book={}
        for gi,(g,members) in enumerate(sorted(groups.items())):
            fold=members[0]["fold"]
            assert g in info[str(fold)]["held"] and g not in info[str(fold)]["train"]
            law,stock,params=laws[fold]
            prior=archive["views"][view]["ledger"][g]["pages"]
            pages=defaultdict(list)
            for row in members:pages[row["page"]].append(row)
            assert set(prior)==set(pages)
            for pi,(p,rows) in enumerate(sorted(pages.items())):
                seed=220400000000+100000000000*vi+100000000*gi+100*pi
                assert prior[p]["seed"]==seed
                assert prior[p]["orders"]==previous.orders(len(rows),seed)
            book[g]=group_record(members,law,stock,params,prior,
                220500000000+100000000000*vi+100000000*gi,audit,budget)
            checkpoint(dict(stage="JOINT_TRAVERSAL_GROUP_COMPLETE",view=view,group=g,records=len(members)))
        prior_summary=archive["views"][view]["assessment"]
        if not owned:
            sealed=base.load("data/metadata/E2204_closure.json")["results"]["views"][view]["assessment"]
            assert prior_summary==sealed
            assert predictive_guard(sealed)
        views[view]=dict(frames=records,fits=info,ledger=book,assessment=assess(book),
            prior_predictive_summary=prior_summary)
    return dict(outcome=verdict(views),views=views,source_policy_counts=archive["source_policy_counts"],
        protected_access=False,source_role="DERIVED_E2204_ALL_TRAIN_FRAMES",
        old_traversal_scores_decoded_integrity_only=True,prior_predictive_guard_applied=not owned,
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
                stream.write(encode(row));stream.flush()
                assert stream.tell()<1024**2
                budget()
            base.write(out+"/"+phase+"_source_journal.json",dict(path=path,sha256=expected,
                role="OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2204_ALL_TRAIN_FRAMES"))
            consumed.append(path)
            result,tables=evaluate(reference.read_archive(path,expected),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<8*1024**2 and len(encode(tables))<4*1024**2
        base.write(out+"/"+phase+"_model_tables.json.gz",tables,True)
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(out+"/"+phase+"_original_failure.json",dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,seconds=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise

def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        assert base.load(OUT+"/preparation/qualification.json")["status"]=="PASS"
        assert base.sha(OWNED_SOURCE)==OWNED_SHA
        path=out+"/invented_prior_result.json.gz"
        shutil.copyfile(ROOT/OWNED_SOURCE,ROOT/path)
        layout=base.load("results/E2202/owned/1795060845274085000/invented_layout.json")
        split,folds=layout["split"],layout["folds"]
        run_once(path,OWNED_SHA,split,folds,out,False,"0"*40,True)
        core.joint.verify_producer_receipt(out,"0"*40,path)
        receipt=run_once(path,OWNED_SHA,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),
            source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,complete=receipt))
    print(out+"/qualification.json")

def main():
    if sys.argv[1:]==["--owned"]:
        owned();return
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
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)));return
    audit="--audit" in sys.argv
    phase="auditor" if audit else "producer"
    assert not (ROOT/OUT/(phase+"_started.json")).exists()
    path,expected=next(iter(SOURCE.items()))
    if audit:core.joint.verify_producer_receipt(OUT,freeze,path)
    split,folds=reference.markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(path,expected,split,folds,OUT,audit,freeze)))

if __name__=="__main__":
    main()
