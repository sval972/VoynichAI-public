"""Calibrate the source-local unavailable-word cue in paired readable writing."""
from collections import Counter
from hashlib import sha256
from math import fsum,log2
from pathlib import Path
import json,shutil,subprocess,sys,time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2198 as historical
from tools import E2202 as native
from tools import E2203_local as local

base,page,encode=historical.base,historical.page,historical.encode
SOURCE={"results/E2198/producer.json.gz":"b67330c499a22fc725f2d74acf6d55a1ed6875b98236473422a4eb36d60ad0ed"}
OWNED_SOURCE="results/E2198/owned/1795047880450637400/producer.json.gz"
OWNED_SHA="dfc409c42531d3477f85bb9017c5e618342d124611fd8e66db4118ba1adf68ae"
OUT="results/E2203"
REG="data/metadata/E2203_registration.json"
CODE="tools/E2203.py"
PROTOCOL="experiments/E2203_READABLE_LOCAL_INTRODUCTIONS_PROTOCOL.md"
HARD_SECONDS=900
FORMS=("facs","dipl")
MODELS=("ROW","ZL_LOCAL","IT_LOCAL")
PANELS=("PRIMARY","UU","PRIMARY_SAME_WIDTH","ALL_WORDS","FF")

def digest(value):
    return sha256(encode(value)).hexdigest()

def matching(a,b,path="root",maximum=None):
    if maximum is None:
        maximum=[0.,""]
    if isinstance(a,dict):
        assert isinstance(b,dict) and a.keys()==b.keys(),path
        for key in a:
            matching(a[key],b[key],path+"."+str(key),maximum)
    elif isinstance(a,list):
        assert isinstance(b,list) and len(a)==len(b),path
        for j,(x,y) in enumerate(zip(a,b,strict=True)):
            matching(x,y,path+"["+str(j)+"]",maximum)
    elif isinstance(a,float):
        assert isinstance(b,float),path
        error=abs(a-b)
        if error>maximum[0]:
            maximum[:]=[error,path]
        assert error<=1e-8,(path,a,b)
    else:
        assert type(a) is type(b) and a==b,(path,a,b)
    return maximum

def projected(archive,owned):
    assert archive["protected_access"] is False
    frames=archive["frames"]
    alphabet=archive["alphabet"]
    assert isinstance(frames,dict) and len(frames)==(87 if owned else 123)
    assert alphabet==sorted(set(alphabet)) and " " in alphabet
    assert all(isinstance(c,str) and len(c)==1 for c in alphabet)
    runs=set()
    orders=set()
    supplied={" "}
    words=records=0
    for p,rows in sorted(frames.items()):
        assert isinstance(p,str) and rows and rows==sorted(rows,key=lambda r:r["order"])
        fold=rows[0]["fold"]
        assert type(fold) is int and 0<=fold<5
        for row in rows:
            assert row["fold"]==fold and type(row["order"]) is int
            assert (p,row["run"]) not in runs and row["order"] not in orders
            runs.add((p,row["run"]))
            orders.add(row["order"])
            assert len(row["line_sha256"])==len(row["source_ids_sha256"])==64
            pairs=row["words"]
            assert len(pairs)>=2 and row["original_words"]==len(pairs)+1
            for pair in pairs:
                assert len(pair)==2
                for word in pair:
                    assert isinstance(word,str) and word and " " not in word
                    supplied.update(word)
            words+=len(pairs)
            records+=1
    assert supplied==set(alphabet) and records==7985 and words==46176
    counts=archive["source_info"]["counts"]
    assert all(counts[k]==n for k,n in (("all_runs",11347),("all_words",59158),("runs",7985),("words",46176)))
    return dict(sorted(frames.items())),tuple(alphabet)

def parameters(archive):
    gate=base.load(historical.GATE)
    assert gate["status"]=="CLOSED" and gate["audit"]=="PASS"
    assert archive["parameter_witness_sha256"]==base.sha(historical.GATE)
    prior={tuple(label):p for label,p in zip(archive["rate_labels"],archive["rate_parameters"],strict=True)}
    result=[]
    for view in native.VIEWS:
        for fold in range(5):
            p=gate["results"]["views"][view]["parameters"][str(fold)]["SPAN"]
            assert p==prior[view,"SPAN",fold] and p["steps"]==12
            result.append(p)
    return result

def group_record(records,laws,params,audit,budget):
    onsets=[p["onset"] for p in params]
    persistences=[p["persistence"] for p in params]
    learned=[native.reference.models.AdaptiveRows(laws[f][0],audit) for f in FORMS]
    stocks=[laws[f][1] for f in FORMS]
    pools=[[],[]]
    banks=[Counter(),Counter()]
    heads=[Counter(),Counter()]
    weights=np.full((2,2,5),-log2(5))
    component_totals=np.zeros((2,10))
    totals={p:dict(n=0,block=np.zeros((2,3)),first=np.zeros((2,3)),remainder=np.zeros((2,3))) for p in PANELS}
    full=np.zeros((2,3))
    primary=[]
    record_scores=[]
    proofs=[]
    membership=Counter()
    symbols=[0,0]
    source_empty_primary=0
    for row in records:
        texts=[" ".join(pair[fi] for pair in row["words"]) for fi in range(2)]
        q=[learned[fi].path(texts[fi]) for fi in range(2)]
        increments=[local.components(texts[fi],q[fi],pools[fi],onsets,persistences,audit) for fi in range(2)]
        component_totals+=np.array([x.sum(axis=1) for x in increments])
        before=full.copy()
        offsets=[0,0]
        for wi,pair in enumerate(row["words"]):
            values={kind:np.zeros((2,3)) for kind in ("block","first","remainder")}
            label="".join("U" if pair[fi] not in stocks[fi] else "F" for fi in range(2))
            membership[label]+=1
            final=wi+1==len(row["words"])
            absent=all(banks[fi][pair[fi]]==0 for fi in range(2))
            headed=all(heads[fi][pair[fi][0]]>0 for fi in range(2))
            chosen=label=="UU" and not final and absent and headed
            same_width=len(pair[0])==len(pair[1])
            selected=["ALL_WORDS"]
            if label=="UU":selected.append("UU")
            if label=="FF":selected.append("FF")
            if chosen:
                selected.append("PRIMARY")
                if same_width:selected.append("PRIMARY_SAME_WIDTH")
                source_empty_primary+=not pools[0] or not pools[1]
            for fi,word in enumerate(pair):
                offset=offsets[fi]
                stop=offset+len(word)+(not final)
                values["first"][fi,0]=log2(q[fi][offset])
                values["remainder"][fi,0]=fsum(log2(v) for v in q[fi][offset+1:stop])
                for panel in range(2):
                    ix=slice(panel*5,(panel+1)*5)
                    first,weights[fi,panel]=local.consume(weights[fi,panel],increments[fi][ix,offset],audit)
                    tail,weights[fi,panel]=local.consume(weights[fi,panel],increments[fi][ix,offset+1:stop].sum(axis=1),audit)
                    values["first"][fi,panel+1]=first
                    values["remainder"][fi,panel+1]=tail
                values["block"][fi]=values["first"][fi]+values["remainder"][fi]
                offsets[fi]=stop
            full+=values["block"]
            for panel in selected:
                entry=totals[panel]
                entry["n"]+=1
                for kind in values:
                    entry[kind]+=values[kind]
            if chosen:
                primary.append(dict(run=row["run"],source_word_index=wi+1,same_width=same_width,
                    changed=pair[0]!=pair[1],head_prior=[heads[fi][pair[fi][0]] for fi in range(2)],
                    first=values["first"].tolist(),remainder=values["remainder"].tolist()))
            for fi,word in enumerate(pair):
                banks[fi][word]+=1
                heads[fi][word[0]]+=1
        assert offsets==list(map(len,texts))
        record_scores.append(dict(run=row["run"],full=(full-before).tolist()))
        proofs.append([row["run"],[len(p) for p in pools],[digest(p) for p in pools]])
        for fi,text in enumerate(texts):
            pools[fi]=native.reference.models.spans.extend_pool(pools[fi],text)
            symbols[fi]+=len(text)
        budget()
    row_proof=[]
    for fi in range(2):
        collapsed=learned[fi].collapsed_bits()
        assert abs(collapsed-full[fi,0])<1e-8
        row_proof.append([digest(learned[fi].export()),collapsed])
        for panel in range(2):
            direct=local.log_sum(component_totals[fi,panel*5:(panel+1)*5],audit)-log2(5)
            assert abs(direct-full[fi,panel+1])<1e-8
    assert sum(membership.values())==sum(len(r["words"]) for r in records)
    return dict(runs=len(records),words=sum(membership.values()),symbols=symbols,membership=dict(membership),
        full=full.tolist(),component_log_likelihoods=component_totals.tolist(),row_proof=row_proof,
        source_proof_sha256=digest(proofs),source_empty_primary=source_empty_primary,
        primary_word_ledger=primary,record_scores=record_scores,
        panels={p:{k:v.tolist() if isinstance(v,np.ndarray) else v for k,v in t.items()} for p,t in totals.items()})

def assess(book,panel,audit):
    cells={p:r for p,r in book.items() if r["panels"][panel]["n"]}
    n=sum(r["panels"][panel]["n"] for r in cells.values())
    ready=n>=150 and len(cells)>=20 and sum(r["runs"] for r in book.values())>=1000 and len(book)>=50
    tests={}
    changes={}
    seed=2203000+1000*PANELS.index(panel)
    for fi,form in enumerate(FORMS):
        for mi,model in enumerate(MODELS[1:],1):
            values={p:(r["panels"][panel]["remainder"][fi][mi]-r["panels"][panel]["remainder"][fi][0])/r["panels"][panel]["n"] for p,r in cells.items()}
            tests[form+"_"+model+"_ROW"]=historical.estimate(values,seed,audit,.02) if ready else dict(status="UNASSESSABLE")
    for mi,model in enumerate(MODELS[1:],1):
        values={p:((r["panels"][panel]["remainder"][1][mi]-r["panels"][panel]["remainder"][1][0])-
            (r["panels"][panel]["remainder"][0][mi]-r["panels"][panel]["remainder"][0][0]))/r["panels"][panel]["n"] for p,r in cells.items()}
        changes[model]=historical.estimate(values,seed,audit,.02) if ready else dict(status="UNASSESSABLE")
    return dict(support=dict(words=n,events=len(cells),total_events=len(book),zero_events=len(book)-len(cells),passes=ready),
        tests=tests,expanded_minus_written=changes,seed=seed)

def full_assessment(book,audit):
    tests={}
    for fi,form in enumerate(FORMS):
        for mi,model in enumerate(MODELS[1:],1):
            values={p:(r["full"][fi][mi]-r["full"][fi][0])/r["symbols"][fi] for p,r in book.items()}
            tests[form+"_"+model+"_ROW"]=historical.estimate(values,2203999,audit,.005)
    return dict(events=len(book),tests=tests,seed=2203999)

def verdict(primary):
    if not primary["support"]["passes"]:
        return "UNASSESSABLE_HISTORICAL_INTRODUCTIONS"
    statuses=[t["status"] for t in primary["tests"].values()]
    if statuses==["POSITIVE"]*4:
        return "KNOWN_READABLE_LOCAL_UNAVAILABLE_GAIN"
    if statuses==["NEGATIVE"]*4:
        return "NEGATIVE_KNOWN_WRITING_INCREMENT"
    if statuses==["EQUIVALENT"]*4:
        return "KNOWN_WRITING_INCREMENT_WITHIN_MARGIN"
    return "OPEN_OR_MIXED"

def evaluate(archive,audit,budget,checkpoint,owned):
    frames,alphabet=projected(archive,owned)
    params=parameters(archive)
    laws,fit_info,tables=historical.fit(frames,alphabet,audit,budget,checkpoint)
    assert fit_info==archive["fits"]
    book={}
    for p,records in frames.items():
        fold=records[0]["fold"]
        assert p in fit_info[str(fold)]["held"] and p not in fit_info[str(fold)]["train"]
        book[p]=group_record(records,laws[fold],params,audit,budget)
        checkpoint(dict(stage="READABLE_LOCAL_EVENT_COMPLETE",event=p,runs=book[p]["runs"],words=book[p]["words"]))
    panels={p:assess(book,p,audit) for p in PANELS}
    if not owned:
        assert panels["UU"]["support"]["words"]==9426
    return dict(outcome=verdict(panels["PRIMARY"]),source_info=archive["source_info"],frames=frames,
        alphabet=list(alphabet),rate_parameters=params,rate_labels=[[v,j] for v in native.VIEWS for j in range(5)],
        parameter_witness_sha256=base.sha(historical.GATE),fits=fit_info,ledger=book,panels=panels,
        full=full_assessment(book,audit),protected_access=False,source_role="DERIVED_E2198_READABLE_CONTROL",
        old_predictive_statistics_decoded_but_unused=True,old_fit_rate_metadata_integrity_only=True,
        new_generation_assessment=False),tables

def finalize(result,out,audit,freeze,consumed,seconds,peak):
    if not audit:
        return page.finalize(result,False,freeze,out,consumed,seconds,peak)
    candidate=out+"/auditor_candidate.json.gz"
    base.write(candidate,result,True)
    receipt=dict(status="CANDIDATE_UNVERIFIED",outcome=result["outcome"],freeze_commit=freeze,
        sources_consumed=consumed,outputs={candidate:base.sha(candidate)},seconds=seconds,peak_working_set_bytes=peak)
    base.write(out+"/auditor_candidate.json",receipt)
    producer=out+"/producer.json.gz"
    original=base.load(out+"/producer_complete.json")
    assert original["freeze_commit"]==freeze and original["outputs"]=={producer:base.sha(producer)}
    maximum=matching(base.readgz(candidate),base.readgz(producer))
    verified=receipt|dict(status="AUDIT_PASS",maximum_audit_delta=maximum)
    base.write(out+"/auditor_complete.json",verified)
    return verified

def run_once(path,expected,out,audit,freeze,owned=False):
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
                role="OWNED_INVENTED_E2198_RESULT" if owned else "DERIVED_E2198_READABLE_CONTROL"))
            consumed.append(path)
            result,tables=evaluate(native.reference.read_archive(path,expected),audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<16*1024**2 and len(encode(tables))<8*1024**2
        base.write(out+"/"+phase+"_model_tables.json.gz",tables,True)
        return finalize(result,out,audit,freeze,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(out+"/"+phase+"_original_failure.json",dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,seconds=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise

def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        assert base.load(OUT+"/preparation/pipeline_qualification.json")["status"]=="PASS"
        assert base.sha(OWNED_SOURCE)==OWNED_SHA
        path=out+"/invented_prior_result.json.gz"
        shutil.copyfile(ROOT/OWNED_SOURCE,ROOT/path)
        run_once(path,OWNED_SHA,out,False,"0"*40,True)
        native.core.joint.verify_producer_receipt(out,"0"*40,path)
        receipt=run_once(path,OWNED_SHA,out,True,"0"*40,True)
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
        native.core.joint.verify_producer_receipt(OUT,freeze,path)
    print(json.dumps(run_once(path,expected,OUT,audit,freeze)))

if __name__=="__main__":
    main()
