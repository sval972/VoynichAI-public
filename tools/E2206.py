"""Compare complete boundary, local-letter and first-matched whole-word laws."""
from collections import defaultdict
from hashlib import sha256
from math import fsum,log,log2
from pathlib import Path
from random import Random
import json,shutil,subprocess,sys,time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2205 as previous
from src.statistics import complete_boundary_cache as model
from src.statistics import complete_record_metrics as metrics

reference,core=previous.reference,previous.core
base,page,encode=previous.base,previous.page,previous.encode
SOURCE={"results/E2205/recovery_v1/producer.json.gz":"f3dfefb9c2e7c555405448cc788a05efeadea0ae662ffd454318e0e472a30baf"}
OWNED_BASE="results/E2205/recovery_v1/owned/1795071970910311600/producer.json.gz"
OWNED_SHA="64e2c065f5d411f7fa865d3f673c3cd735c912ea559efdbef58cd0968e4a6d04"
OUT="results/E2206"
REG="data/metadata/E2206_registration.json"
CODE="tools/E2206.py"
PROTOCOL="experiments/E2206_COMPLETE_RECORD_WORD_REINFORCEMENT_PROTOCOL.md"
HARD_SECONDS=1500
VIEWS=previous.VIEWS
MODELS=("ROW","LOCAL","ROW_CACHE","LOCAL_CACHE")
METRICS=previous.METRICS+("CODEPOINTS_PER_RECORD","FIRST_WIDTH_COUNT")
MARGINS=previous.MARGINS+(2.,.05)
CONTRASTS=(("LOCAL_CACHE_ROW_CACHE",3,2),("LOCAL_CACHE_LOCAL",3,1),("LOCAL_CACHE_ROW",3,0),
    ("ROW_CACHE_ROW",2,0),("LOCAL_ROW",1,0))

def digest(value):
    return sha256(encode(value)).hexdigest()

def logmean(values,audit):
    peak=max(values)
    return peak+log2(fsum(2**(x-peak) for x in values))-log2(len(values))

def score_group(records,law,hazard,params,audit,budget):
    pages=defaultdict(list)
    for row in records:pages[row["page"]].append(row)
    book={}
    for p,rows in sorted(pages.items()):
        directional=[]
        aligned=[]
        rate_integrals=[]
        count_proofs=[]
        word_proofs=[]
        for reverse in (False,True):
            ordered=rows[::-1] if reverse else rows
            texts=[r["text"] for r in ordered]
            raw=model.score_page(texts,law,hazard,params,False,audit,budget)
            local=model.score_page(texts,law,hazard,params,True,audit,budget)
            directional.append([raw["full"][0],local["full"][0],raw["full"][1],local["full"][1]])
            values=[[a[0],b[0],a[1],b[1]] for a,b in zip(raw["records"],local["records"],strict=True)]
            aligned.append(values[::-1] if reverse else values)
            rate_integrals.append([raw["rate_log_integral"],local["rate_log_integral"]])
            count_proofs.extend((digest(raw["row_counts"]),digest(local["row_counts"])))
            word_proofs.extend((digest(raw["word_counts"]),digest(local["word_counts"])))
        assert max(abs(directional[0][0]-directional[1][0]),0.)<1e-8
        assert len(set(count_proofs))==len(set(word_proofs))==1
        book[p]=dict(full=[logmean([r[j] for r in directional],audit) for j in range(4)],
            directional_full=directional,record_scores=aligned,rate_log_integrals=rate_integrals,
            rate_degree=sum(len(r["source_word_indices"]) for r in rows),
            row_counts_sha256=count_proofs[0],word_counts_sha256=word_proofs[0])
    odds,endings=model.boundary_evidence([r["text"] for r in records],law,hazard)
    assert int(sum(endings))==len(records)
    integrated=model.extent_log_probability(odds,endings,audit)
    at_one=fsum(float(x) for x in odds[endings])-fsum(np.logaddexp(0.,odds))
    correction=(integrated-at_one)/model.LN2
    return dict(pages=book,full=[fsum(r["full"][j] for r in book.values())+correction for j in range(4)],
        records=len(records),words=sum(len(r["source_word_indices"]) for r in records),
        symbols=sum(len(r["text"]) for r in records),
        common_ending=dict(eligible=len(odds),endings=int(sum(endings)),log_integral=integrated,
            log_at_one=at_one,correction_bits=correction))

def generated_group(records,law,hazard,stock,params,seed,mi,draw,audit,budget):
    name=MODELS[mi]
    local=name in ("LOCAL","LOCAL_CACHE")
    cached=name in ("ROW_CACHE","LOCAL_CACHE")
    scale=Random(seed+90000000+draw).gammavariate(2.,1.)
    scaled=model.ScaledBoundaryLaw(hazard,scale)
    pages=defaultdict(list)
    for row in records:pages[row["page"]].append(row)
    output=[]
    components=[]
    page_counts=[]
    sufficient={}
    for pi,(p,rows) in enumerate(sorted(pages.items())):
        rng=Random(seed+1000000*mi+10000*pi+draw)
        direction=rng.randrange(2)
        weight=rng.random() if cached else None
        order=list(range(len(rows)))[::(-1 if direction else 1)]
        features=model.LetterFeatures(law,params,local,audit)
        memory=model.WordMemory()
        texts=[None]*len(rows)
        for ri in order:
            texts[ri]=model.generate_record(features,scaled,memory,weight,rng)
            budget()
        output.append([p,[[r["locus"],text] for r,text in zip(rows,texts,strict=True)]])
        components.append([p,direction,weight])
        count,suff=metrics.page_statistics(texts,stock,law.alphabet,audit)
        page_counts.append(count)
        sufficient[p]=suff
    return dict(sha256=digest(output),extent_scale=scale,components=components,
        counts=metrics.combine_counts(page_counts),page_sufficient=sufficient)

def assess(book,vi,audit):
    ready=sum(r["words"] for r in book.values())>=1000 and len(book)>=20
    tests={}
    for name,a,b in CONTRASTS:
        values={g:(r["full"][a]-r["full"][b])/r["symbols"] for g,r in book.items()}
        tests[name]=core.joint.memory.infer(values,2206000+1000*vi,audit,.005) if ready else dict(status="UNASSESSABLE")
    actual=np.mean([metrics.rates(r["observed"]) for _,r in sorted(book.items())],axis=0)
    actual_corr=metrics.correlation([s for _,r in sorted(book.items()) for _,s in sorted(r["observed_sufficient"].items())],audit)
    generation={}
    for model_name in MODELS:
        draws=np.array([np.mean([metrics.rates(r["generation"][model_name][draw]["counts"])
            for _,r in sorted(book.items())],axis=0) for draw in range(19)])
        cells={}
        for j,(name,margin) in enumerate(zip(METRICS[:7],MARGINS[:7],strict=True)):
            lo,hi,mean=float(draws[:,j].min()),float(draws[:,j].max()),float(draws[:,j].mean())
            cells[name]=dict(actual=float(actual[j]),mean=mean,range=[lo,hi],margin=margin,
                passes=bool(lo<=actual[j]<=hi and abs(mean-actual[j])<=margin))
        correlations=[metrics.correlation([s for _,r in sorted(book.items())
            for _,s in sorted(r["generation"][model_name][draw]["page_sufficient"].items())],audit) for draw in range(19)]
        if actual_corr is None or any(value is None for value in correlations):
            cells["FIRST_WIDTH_COUNT"]=dict(actual=actual_corr,mean=None,range=None,margin=.05,
                values=correlations,passes=False,status="UNDEFINED_CORRELATION")
        else:
            mean=fsum(correlations)/19
            lo,hi=min(correlations),max(correlations)
            cells["FIRST_WIDTH_COUNT"]=dict(actual=actual_corr,mean=mean,range=[lo,hi],margin=.05,
                values=correlations,passes=bool(lo<=actual_corr<=hi and abs(mean-actual_corr)<=.05),status="ASSESSED")
        generation[model_name]=dict(joint=all(c["passes"] for c in cells.values()),tests=cells)
    return dict(support=dict(words=sum(r["words"] for r in book.values()),groups=len(book),passes=ready,
        actual_correlation_defined=actual_corr is not None),tests=tests,generation=generation,seed=2206000+1000*vi)

def verdict(views):
    if not all(v["assessment"]["support"]["passes"] and v["assessment"]["support"]["actual_correlation_defined"] for v in views.values()):
        return "UNASSESSABLE_COMPLETE_RECORD"
    positive=all(v["assessment"]["tests"][name]["status"]=="POSITIVE" for v in views.values() for name,_,_ in CONTRASTS[:3])
    joint=all(v["assessment"]["generation"]["LOCAL_CACHE"]["joint"] for v in views.values())
    if positive and joint:return "COMBINED_COMPLETE_RECORD_CANDIDATE"
    return "COMBINED_CRITERION_NOT_MET"

def evaluate(archive,split,folds,audit,budget,checkpoint,owned):
    frames=reference.projected(archive,split,folds,owned)
    views,tables={},{}
    for vi,view in enumerate(VIEWS):
        records=frames[view]
        assert all(len(r["text"].split(" "))>=2 for r in records)
        laws,info,tables[view]=reference.spatial.fitted(records,view,audit,budget)
        assert info==archive["views"][view]["fits"]
        hazards={}
        for fold in range(5):
            texts=[r["text"] for r in records if r["fold"] not in (fold,(fold+1)%5)]
            h=model.BoundaryLaw(texts,laws[fold][0].alphabet,audit)
            hazards[fold]=h
            tables[view][str(fold)]["boundary"]=h.export()
            budget()
        groups=defaultdict(list)
        for row in records:groups[row["group"]].append(row)
        book={}
        for gi,(g,members) in enumerate(sorted(groups.items())):
            fold=members[0]["fold"]
            assert g in info[str(fold)]["held"] and g not in info[str(fold)]["train"]
            law,stock,params=laws[fold]
            h=hazards[fold]
            result=score_group(members,law,h,params,audit,budget)
            page_strings=defaultdict(list)
            for row in members:page_strings[row["page"]].append(row["text"])
            observed=[metrics.page_statistics(texts,stock,law.alphabet,audit) for _,texts in sorted(page_strings.items())]
            result["observed"]=metrics.combine_counts([r[0] for r in observed])
            result["observed_sufficient"]={p:r[1] for (p,_),r in zip(sorted(page_strings.items()),observed,strict=True)}
            seed=220600000000+100000000000*vi+100000000*gi
            result["generation_seed"]=seed
            result["generation"]={name:[generated_group(members,law,h,stock,params,seed,mi,draw,audit,budget)
                for draw in range(19)] for mi,name in enumerate(MODELS)}
            book[g]=result
            checkpoint(dict(stage="COMPLETE_RECORD_GROUP_COMPLETE",view=view,group=g,records=len(members)))
        views[view]=dict(frames=records,fits=info,ledger=book,assessment=assess(book,vi,audit))
    return dict(outcome=verdict(views),views=views,source_policy_counts=archive["source_policy_counts"],
        protected_access=False,source_role="DERIVED_E2205_ALL_TRAIN_FRAMES",
        prior_generation_scores_decoded_but_unused=True,exact_query_lengths_supplied=False,
        minimum_retained_words_supplied=2,parameter_witness_sha256=base.sha(reference.GATE)),tables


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
                role="OWNED_INVENTED_STRESS" if owned else "DERIVED_E2205_ALL_TRAIN_FRAMES"))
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
    from tools.E2206_prepare import fixture
    try:
        assert base.load(OUT+"/preparation/qualification.json")["status"]=="PASS"
        path,expected,layout=fixture(out)
        run_once(path,expected,layout["split"],layout["folds"],out,False,"0"*40,True)
        core.joint.verify_producer_receipt(out,"0"*40,path)
        receipt=run_once(path,expected,layout["split"],layout["folds"],out,True,"0"*40,True)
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
