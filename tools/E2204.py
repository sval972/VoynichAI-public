"""Compare normalized page laws under fixed intact-record traversals."""
from collections import defaultdict
from hashlib import sha256
from math import fsum,log2
from pathlib import Path
from random import Random
import json,shutil,subprocess,sys,time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2202 as previous

reference,core=previous.reference,previous.core
base,page,encode=previous.base,previous.page,previous.encode
SOURCE={"results/E2202/producer.json.gz":"15b57a4a26e3ee1c2aa2b3e1b69f09f08b2a8e501c82c125a7afbd490ddd9c0d"}
OWNED_SOURCE="results/E2202/owned/1795062285729470600/producer.json.gz"
OWNED_SHA="cb71e89569da60d949395adf4b576bf0b423560abba736041bc3d74fa700e93d"
OUT="results/E2204"
REG="data/metadata/E2204_registration.json"
CODE="tools/E2204.py"
PROTOCOL="experiments/E2204_RECORD_TRAVERSAL_PROTOCOL.md"
HARD_SECONDS=600
VIEWS=previous.VIEWS
MODELS=("ROW","FORWARD","REVERSE","SYMMETRIC","PERMUTATION_MIX")
CONTRASTS=(("FORWARD_REVERSE",1,2),("SYMMETRIC_PERMUTATION",3,4),
    ("FORWARD_ROW",1,0),("REVERSE_ROW",2,0),("SYMMETRIC_ROW",3,0),("PERMUTATION_ROW",4,0))

def digest(value):
    return sha256(encode(value)).hexdigest()

def logmean(values,audit):
    peak=max(values)
    total=fsum(2**(x-peak) for x in values) if audit else float(np.exp2(np.asarray(values)-peak).sum())
    return peak+log2(total)-log2(len(values))

def orders(n,seed,audit=False):
    forward=list(range(n))
    result=[forward,list(reversed(forward))]
    for j in range(9):
        row=list(range(n))
        Random(seed+j).shuffle(row)
        result.extend((row,list(reversed(row))))
    assert len(result)==20 and all(sorted(row)==forward for row in result)
    assert all(result[j+1]==list(reversed(result[j])) for j in range(0,20,2))
    return result

def traversal(records,order,law,stock,params,audit,budget):
    learned=reference.models.AdaptiveRows(law,audit)
    pool=[]
    scores=[None]*len(records)
    proofs=[]
    for ri in order:
        row=records[ri]
        text=row["text"]
        q=learned.path(text)
        increments=previous.local.filter_local(text,q,pool,params["onset"],params["persistence"],audit)
        unfamiliar=[]
        familiar=[]
        offset=0
        for wi,word in enumerate(text.split(" ")):
            stop=offset+len(word)+(wi+1<len(row["source_word_indices"]))
            (familiar if word in stock else unfamiliar).append(fsum(increments[offset:stop]))
            offset=stop
        assert offset==len(text)
        scores[ri]=[fsum(log2(x) for x in q),fsum(increments),fsum(unfamiliar),fsum(familiar)]
        assert abs(scores[ri][1]-scores[ri][2]-scores[ri][3])<1e-9
        proofs.append([row["locus"],len(pool),digest(pool)])
        pool=reference.models.spans.extend_pool(pool,text)
        budget()
    total=[fsum(row[j] for row in scores) for j in range(4)]
    collapsed=learned.collapsed_bits()
    assert abs(collapsed-total[0])<1e-9
    return dict(scores=scores,total=total,row_counts_sha256=digest(learned.export()),
        row_collapsed=collapsed,source_proof_sha256=digest(proofs))

def page_record(records,law,stock,params,seed,audit,budget):
    permutations=orders(len(records),seed,audit)
    runs=[traversal(records,order,law,stock,params,audit,budget) for order in permutations]
    row_delta=max(abs(r["total"][0]-runs[0]["total"][0]) for r in runs)
    assert row_delta<1e-9
    assert all(r["row_counts_sha256"]==runs[0]["row_counts_sha256"] for r in runs)
    values=[r["total"][1] for r in runs]
    totals=[runs[0]["total"][0],values[0],values[1],logmean(values[:2],audit),logmean(values,audit)]
    variable=len(set(r["text"] for r in records))
    responsive=sum(abs(a[1]-b[1])>1e-10 for a,b in zip(runs[0]["scores"],runs[1]["scores"],strict=True))
    return dict(seed=seed,orders=permutations,traversals=runs,full=totals,
        records=len(records),symbols=sum(len(r["text"]) for r in records),
        distinct_records=variable,structural_records=len(records) if variable>=2 else 0,
        locality_structural_records=len(records) if variable>=3 else 0,
        responsive_records=responsive,
        locality_responsive=abs(totals[3]-totals[4])>1e-10,
        maximum_row_invariance_error=row_delta)

def group_record(records,law,stock,params,seed,audit,budget):
    pages=defaultdict(list)
    for record in records:
        pages[record["page"]].append(record)
    book={p:page_record(rows,law,stock,params,seed+100*pi,audit,budget)
        for pi,(p,rows) in enumerate(sorted(pages.items()))}
    return dict(pages=book,records=len(records),words=sum(len(r["source_word_indices"]) for r in records),
        symbols=sum(len(r["text"]) for r in records),
        full=[fsum(r["full"][j] for r in book.values()) for j in range(5)],
        structural_records=sum(r["structural_records"] for r in book.values()),
        locality_structural_records=sum(r["locality_structural_records"] for r in book.values()),
        responsive_records=sum(r["responsive_records"] for r in book.values()),
        locality_responsive_pages=sum(r["locality_responsive"] for r in book.values()),
        maximum_row_invariance_error=max(r["maximum_row_invariance_error"] for r in book.values()))

def assess(book,vi,audit):
    support=dict(records=sum(r["records"] for r in book.values()),groups=len(book),
        structural_records=sum(r["structural_records"] for r in book.values()),
        structural_groups=sum(r["structural_records"]>0 for r in book.values()),
        responsive_records=sum(r["responsive_records"] for r in book.values()),
        responsive_groups=sum(r["responsive_records"]>0 for r in book.values()),
        locality_structural_records=sum(r["locality_structural_records"] for r in book.values()),
        locality_structural_groups=sum(r["locality_structural_records"]>0 for r in book.values()),
        locality_responsive_pages=sum(r["locality_responsive_pages"] for r in book.values()),
        locality_responsive_groups=sum(r["locality_responsive_pages"]>0 for r in book.values()))
    support["primary_passes"]=support["records"]>=300 and support["groups"]>=20 and min(support["structural_records"],support["responsive_records"])>=100 and min(support["structural_groups"],support["responsive_groups"])>=20
    support["locality_passes"]=support["records"]>=300 and support["groups"]>=20 and support["locality_structural_records"]>=100 and support["locality_structural_groups"]>=20 and support["locality_responsive_pages"]>=20 and support["locality_responsive_groups"]>=20
    tests={}
    for ci,(name,a,b) in enumerate(CONTRASTS):
        ready=support["locality_passes"] if ci==1 else support["primary_passes"]
        values={g:(row["full"][a]-row["full"][b])/row["symbols"] for g,row in book.items()}
        tests[name]=core.joint.memory.infer(values,2204000+1000*vi,audit,.005) if ready else dict(status="UNASSESSABLE")
    return dict(support=support,tests=tests,seed=2204000+1000*vi)

def verdict(views):
    panels=[row["assessment"] for row in views.values()]
    if not all(p["support"]["primary_passes"] for p in panels):
        return "UNASSESSABLE_RECORD_DIRECTION"
    statuses=[p["tests"]["FORWARD_REVERSE"]["status"] for p in panels]
    if statuses==["POSITIVE"]*2:return "FORWARD_RECORD_PREFERENCE"
    if statuses==["NEGATIVE"]*2:return "REVERSE_RECORD_PREFERENCE"
    if statuses==["EQUIVALENT"]*2:return "RECORD_DIRECTION_WITHIN_MARGIN"
    return "OPEN_OR_MIXED"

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
        invariance=0.
        for gi,(g,members) in enumerate(sorted(groups.items())):
            fold=members[0]["fold"]
            assert g in info[str(fold)]["held"] and g not in info[str(fold)]["train"]
            law,stock,params=laws[fold]
            book[g]=group_record(members,law,stock,params,
                220400000000+100000000000*vi+100000000*gi,audit,budget)
            old=archive["views"][view]["ledger"][g]["full"]
            invariance=max(invariance,abs(book[g]["full"][0]-old[1]),abs(book[g]["full"][1]-old[2]))
            assert invariance<1e-9
            checkpoint(dict(stage="TRAVERSAL_GROUP_COMPLETE",view=view,group=g,
                records=len(members),responsive=book[g]["responsive_records"]))
        views[view]=dict(frames=records,fits=info,ledger=book,assessment=assess(book,vi,audit),
            old_forward_row_local_maximum_error=invariance)
    return dict(outcome=verdict(views),views=views,source_policy_counts=archive["source_policy_counts"],
        protected_access=False,source_role="DERIVED_E2202_ALL_TRAIN_FRAMES",
        old_scores_used_for_integrity_only=True,new_generation_assessment=False,
        parameter_witness_sha256=base.sha(reference.GATE)),tables

def run_once(path,expected,split,folds,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(out+"/"+phase+"_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        if peak>=512*1024**2 or time.monotonic()-start>=HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")
    try:
        with (ROOT/out/(phase+"_progress.jsonl")).open("xb") as stream:
            def checkpoint(row):
                stream.write(encode(row))
                stream.flush()
                assert stream.tell()<1024**2
                budget()
            base.write(out+"/"+phase+"_source_journal.json",dict(path=path,sha256=expected,
                role="OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2202_ALL_TRAIN_FRAMES"))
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
        assert base.load(OUT+"/preparation/mathematical_qualification.json")["status"]=="PASS"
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
    if audit:core.joint.verify_producer_receipt(OUT,freeze,path)
    split,folds=reference.markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(path,expected,split,folds,OUT,audit,freeze)))

if __name__=="__main__":
    main()
