"""Compare page-row adaptation and coherent spans on the same paid records."""
from collections import Counter,defaultdict
from hashlib import sha256
from io import BytesIO
from math import fsum,log2
from pathlib import Path
from random import Random
import gzip,json,subprocess,sys,time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1800))
from tools import E2199 as spatial
from tools import E2200_models as models
previous=spatial.previous
base,page,encode,markers=spatial.base,spatial.page,spatial.encode,spatial.markers
SOURCE={"results/E2199/producer.json.gz":"f4c70d1d29541925cfed7f22246d029b7f2857a5a510b4ae64cbf58d1f200e5f"}
VIEWS=spatial.VIEWS
OUT="results/E2200"
REG="data/metadata/E2200_registration.json"
PROTOCOL="experiments/E2200_ADAPTIVE_ROW_SPAN_PROTOCOL.md"
CODE="tools/E2200.py"
GATE=spatial.GATE
HARD_SECONDS=750
MODELS=("FRESH","ROW","SPAN","HYBRID")
PANELS=("FULL","UNFAMILIAR","FAMILIAR")
CONTRASTS=(("HYBRID_ROW",3,1),("ROW_FRESH",1,0),("SPAN_FRESH",2,0),
    ("HYBRID_FRESH",3,0),("HYBRID_SPAN",3,2),("ROW_SPAN",1,2))

def digest(value):
    return sha256(encode(value)).hexdigest()

def read_archive(path,expected):
    blob=(ROOT/path).read_bytes()
    assert len(blob)<16*1024**2 and sha256(blob).hexdigest()==expected
    with gzip.GzipFile(fileobj=BytesIO(blob)) as stream:
        decoded=stream.read(16*1024**2+1)
    assert len(decoded)<16*1024**2
    return json.loads(decoded)

def projected(archive,split,folds,owned):
    assert archive["protected_access"] is False
    assert set(archive["views"])==set(VIEWS)
    result={}
    for vi,view in enumerate(VIEWS):
        records=archive["views"][view]["frames"]
        identities=set()
        for row in records:
            g=row["group"]
            assert split[g]["split"]=="train"
            assert row["fold"]==folds[g] and row["page"] in split[g]["pages"]
            assert row["locus"].startswith(row["page"]+".")
            identity=row["page"],row["locus"]
            assert identity not in identities
            identities.add(identity)
            text=row["text"]
            assert isinstance(text,str) and text and set(text)<=set(previous.ALPHABET)
            assert not text.startswith(" ") and not text.endswith(" ") and "  " not in text
            indices=row["source_word_indices"]
            assert len(indices)==len(text.split(" ")) and indices==sorted(set(indices)) and min(indices)>=1
        assert len(records)==(682,1575)[vi]
        assert sum(len(r["text"].split(" ")) for r in records)==(5000,12676)[vi]
        assert len({r["group"] for r in records})==((45,45) if owned else (43,45))[vi]
        assert records==sorted(records,key=lambda r:(r["page"],r["start"],r["locus"]))
        result[view]=records
    return result

def generate(records,law,stock,params,seed,audit,budget):
    pages=defaultdict(list)
    for record in records:
        pages[record["page"]].append(record)
    assert len(pages)<100
    generated={}
    for mi,model in enumerate(MODELS):
        source_model=model in ("SPAN","HYBRID")
        cohorts=[]
        for draw in range(19):
            output=[]
            texts=[]
            for pi,(p,members) in enumerate(sorted(pages.items())):
                rng=Random(seed+1000000*mi+10000*pi+draw)
                learned=models.AdaptiveRows(law,audit) if model in ("ROW","HYBRID") else None
                pool=[]
                here=[]
                for record in members:
                    source=pool if source_model else []
                    if learned is None:
                        text=models.spans.draw_line(len(record["text"]),source,law,
                            params["onset"],params["persistence"],False,rng,audit)
                    else:
                        text=models.draw_adaptive(len(record["text"]),source,law,learned,
                            params["onset"],params["persistence"],rng,audit)
                    assert len(text)==len(record["text"])
                    here.append(text)
                    texts.append(text)
                    if source_model:
                        pool=models.spans.extend_pool(pool,text)
                    budget()
                output.append([p,here])
            cohorts.append(dict(sha256=digest(output),moments=previous.moments(texts,stock)))
        generated[model]=cohorts
    return dict(seed=seed,models=generated)

def group_record(records,law,stock,params,seed,audit,budget):
    totals={p:np.zeros(4) for p in PANELS}
    sizes=Counter()
    counts=Counter(lines=len(records),words=0,symbols=0,no_pool=0,truncated=0)
    pages=defaultdict(list)
    for record in records:
        pages[record["page"]].append(record)
    proof=[]
    row_proof=[]
    texts=[]
    for p,members in sorted(pages.items()):
        learned=models.AdaptiveRows(law,audit)
        pool=[]
        available=0
        row_terms=[]
        for record in members:
            text=record["text"]
            fixed=law.path(text)
            adaptive=learned.path(text)
            row_terms.extend(map(log2,adaptive))
            increment=[np.log2(fixed),np.log2(adaptive)]
            for q in (fixed,adaptive):
                copied,_=previous.span.filter_line(text,q,pool,law.alphabet,
                    params["onset"],params["persistence"],False,audit)
                increment.append(copied)
            increment=np.array(increment)
            totals["FULL"]+=increment.sum(axis=1)
            sizes["FULL"]+=len(text)
            offset=0
            for word in text.split(" "):
                stop=offset+len(word)+(offset+len(word)<len(text))
                panel="FAMILIAR" if word in stock else "UNFAMILIAR"
                totals[panel]+=increment[:,offset:stop].sum(axis=1)
                sizes[panel]+=1
                offset=stop
            assert offset==len(text)
            counts.update(words=len(text.split(" ")),symbols=len(text),no_pool=not pool,truncated=available>512)
            proof.append([p,record["locus"],len(pool),digest(pool),available])
            pool=models.spans.extend_pool(pool,text)
            available+=len(text)
            texts.append(text)
            budget()
        collapsed=learned.collapsed_bits()
        assert abs(collapsed-fsum(row_terms))<1e-9
        row_proof.append([p,digest(learned.export()),collapsed])
    assert np.max(np.abs(totals["FULL"]-totals["UNFAMILIAR"]-totals["FAMILIAR"]))<1e-9
    return dict(counts=dict(counts),panels={p:dict(n=sizes[p],sums=totals[p].tolist()) for p in PANELS},
        source_proof_sha256=digest(proof),row_proof=row_proof,
        observed=previous.moments(texts,stock),
        generation=generate(records,law,stock,params,seed,audit,budget))

def assess(book,panel,vi,audit):
    cells={g:r for g,r in book.items() if r["panels"][panel]["n"]}
    n=sum(r["panels"][panel]["n"] for r in cells.values())
    lines=sum(r["counts"]["lines"] for r in cells.values())
    ready=lines>=200 and len(cells)>=20 if panel=="FULL" else n>=150 and len(cells)>=15
    tests={}
    for ci,(name,a,b) in enumerate(CONTRASTS):
        values={g:(r["panels"][panel]["sums"][a]-r["panels"][panel]["sums"][b])/r["panels"][panel]["n"]
            for g,r in cells.items()}
        seed=2200000+1000*vi+100*PANELS.index(panel)+ci
        tests[name]=previous.joint.memory.infer(values,seed,audit,.005 if panel=="FULL" else .02) if ready else dict(status="UNASSESSABLE")
    return dict(support=dict(n=n,lines=lines,groups=len(cells),passes=ready),tests=tests)

def generation_summary(book):
    actual=np.mean([previous.moment_rates(r["observed"]) for _,r in sorted(book.items())],axis=0)
    result={}
    for model in MODELS:
        draws=np.array([np.mean([previous.moment_rates(r["generation"]["models"][model][k]["moments"])
            for _,r in sorted(book.items())],axis=0) for k in range(19)])
        tests={}
        for j,(name,margin) in enumerate(zip(previous.METRICS,previous.TOLERANCES,strict=True)):
            lo,hi,mean=float(draws[:,j].min()),float(draws[:,j].max()),float(draws[:,j].mean())
            tests[name]=dict(actual=float(actual[j]),mean=mean,range=[lo,hi],margin=margin,
                passes=bool(lo<=actual[j]<=hi and abs(mean-actual[j])<=margin))
        result[model]=dict(joint=all(t["passes"] for t in tests.values()),tests=tests,
            zero_word_groups=[sum(r["generation"]["models"][model][k]["moments"][1]==0 for r in book.values()) for k in range(19)],
            zero_pair_groups=[sum(r["generation"]["models"][model][k]["moments"][3]==0 for r in book.values()) for k in range(19)])
    return result

def verdict(views):
    if any(not v["panels"]["FULL"]["support"]["passes"] for v in views.values()):
        return "UNASSESSABLE_ROW_SPAN"
    tests=[v["panels"]["FULL"]["tests"] for v in views.values()]
    statuses=[t["HYBRID_ROW"]["status"] for t in tests]
    if statuses==["POSITIVE"]*2:
        if not all(t["ROW_FRESH"]["status"]=="POSITIVE" for t in tests):
            return "HYBRID_INCREMENT_ROW_REFERENCE_CRITERION_NOT_MET"
        joint=all(v["generation"]["HYBRID"]["joint"] for v in views.values())
        return "HYBRID_INCREMENT_"+("JOINT_ADEQUATE" if joint else "PREDICTIVE_ONLY")
    if statuses==["NEGATIVE"]*2:
        return "ROW_PREFERRED_TO_FIXED_HYBRID"
    if statuses==["EQUIVALENT"]*2:
        return "SPAN_INCREMENT_WITHIN_MARGIN"
    return "OPEN_OR_MIXED"

def evaluate(archive,split,folds,audit,budget,checkpoint,owned):
    frames=projected(archive,split,folds,owned)
    views,tables={},{}
    gate=base.load(GATE)
    for vi,view in enumerate(VIEWS):
        records=frames[view]
        laws,info,tables[view]=spatial.fitted(records,view,audit,budget)
        groups=defaultdict(list)
        for record in records:
            groups[record["group"]].append(record)
        book={}
        for gi,(g,members) in enumerate(sorted(groups.items())):
            fold=members[0]["fold"]
            assert all(r["fold"]==fold for r in members)
            assert g in info[str(fold)]["held"] and g not in info[str(fold)]["train"]
            book[g]=group_record(members,*laws[fold],
                220000000000+100000000000*vi+100000000*gi,audit,budget)
            checkpoint(dict(stage="ROW_SPAN_GROUP_COMPLETE",view=view,group=g,counts=book[g]["counts"]))
        panels={p:assess(book,p,vi,audit) for p in PANELS}
        invariance=None
        if not owned:
            expected=gate["results"]["views"][view]["panels"]["FULL"]
            found=panels["FULL"]
            assert found["support"]==expected["support"]
            a=found["tests"]["SPAN_FRESH"]["effect"]
            b=expected["tests"]["SPAN_FRESH"]
            delta=max(abs(a["mean"]-b["mean"]),*(abs(x-y) for x,y in zip(a["deletion"],b["deletion"],strict=True)))
            assert delta<1e-9
            invariance=dict(original_span_point_deletion_maximum_error=delta,original_counts_identical=True)
        views[view]=dict(frames=records,fits=info,ledger=book,panels=panels,
            generation=generation_summary(book),original_span_invariance=invariance)
    return dict(outcome=verdict(views),views=views,source_policy_counts=archive["source_policy_counts"],
        protected_access=False,source_role="DERIVED_E2199_ALL_TRAIN_FRAMES",
        original_archive_statistics_decoded_but_unused=True,parameter_witness_sha256=base.sha(GATE)),tables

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
                role="OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2199_ALL_TRAIN_FRAMES"))
            consumed.append(path)
            result,tables=evaluate(read_archive(path,expected),split,folds,audit,budget,checkpoint,owned)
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
    raw_path,raw_sha,split,folds=spatial.fixture(out)
    raw=markers.edits.read_archive(raw_path,raw_sha,True)
    entries,policy=markers.edits.parse_records(raw,split,folds,False,lambda:None,True)
    material=previous.joint.grouped.input_rows(raw,entries,False,lambda:None)
    archive=dict(views={v:dict(frames=previous.line_records(material[v])) for v in VIEWS},
        source_policy_counts=policy,protected_access=False,
        unused_previous_statistics=dict(label="OWNED_IGNORED_FIELDS",scores=[-1.,2.]))
    path=out+"/invented_frames.json.gz"
    base.write(path,archive,True)
    return path,base.sha(path),split,folds

def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        assert base.load(OUT+"/preparation/pipeline_qualification.json")["status"]=="PASS"
        path,expected,split,folds=fixture(out)
        base.write(out+"/invented_layout.json",dict(split=split,folds=folds))
        run_once(path,expected,split,folds,out,False,"0"*40,True)
        previous.joint.verify_producer_receipt(out,"0"*40,path)
        receipt=run_once(path,expected,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(v["panels"]["FULL"]["support"]["passes"] for v in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),
            source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,complete=receipt,
        checks=["complete derived TRAIN-frame schema and roles","collapsed per-page row likelihood and fixed span processes",
            "off-group fits and original fixed parameters","complete predictions, generations and both finalizers"]))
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
        previous.joint.verify_producer_receipt(OUT,freeze,path)
    split,folds=markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(path,expected,split,folds,OUT,audit,freeze)))

if __name__=="__main__":
    main()
