"""Matched spatial source prefixes for conditional complete-page forecasts."""
from collections import Counter,defaultdict,deque
from copy import deepcopy
from hashlib import sha256
from math import fsum
from pathlib import Path
from random import Random
import gzip,json,subprocess,sys,time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1800))
from tools import E2194 as previous
from tools import E2198_span as memory
from tools import E1296 as faces
base,page,encode,markers=previous.base,previous.page,previous.encode,previous.markers
SOURCE,VIEWS=previous.SOURCE,previous.VIEWS
OUT="results/E2199"
REG="data/metadata/E2199_registration.json"
PROTOCOL="experiments/E2199_SPATIAL_SOURCE_SCOPE_PROTOCOL.md"
CODE="tools/E2199.py"
GATE="data/metadata/E2194_closure.json"
HARD_SECONDS=750
MODELS=("FRESH","SAME","OPPOSITE")
PANELS=("FULL","UNFAMILIAR","FAMILIAR")
CONTRASTS=(("SAME_OPPOSITE",1,2),("SAME_FRESH",1,0),("OPPOSITE_FRESH",2,0))

def digest(value):
    return sha256(encode(value)).hexdigest()

def prefixes(records,audit):
    result=[([],0)]
    count=0
    pool=deque(maxlen=512) if audit else []
    for record in records:
        text=record["text"]
        if audit:
            pool.extend((c,i+1<len(text)) for i,c in enumerate(text))
        else:
            pool=memory.extend_pool(pool,text)
        count+=len(text)
        result.append((list(pool),count))
    return result

def matched(a,b):
    n=min(512,a[1],b[1])
    return (a[0][-n:],b[0][-n:]) if n else ([],[])

def paired(records,split):
    pages=defaultdict(list)
    for record in records:
        pages[record["page"]].append(record)
    mapping={}
    for p,rows in sorted(pages.items()):
        other=faces.counterpart(p,rows[0]["group"],split)
        if other in pages:
            assert all(r["group"]==rows[0]["group"] and r["fold"]==rows[0]["fold"] for r in pages[other])
            mapping[p]=other
    assert all(mapping[q]==p for p,q in mapping.items())
    return dict(pages),mapping

def fitted(records,view,audit,budget):
    gate=base.load(GATE)
    assert gate["status"]=="CLOSED" and gate["audit"]=="PASS"
    laws,info,tables={},{},{}
    for fold in range(5):
        build=[r for r in records if r["fold"] not in (fold,(fold+1)%5)]
        train=sorted({r["group"] for r in build})
        held=sorted({r["group"] for r in records if r["fold"]==fold})
        assert train and held and not set(train)&set(held)
        texts=[r["text"] for r in build]
        stock={w for text in texts for w in text.split(" ")}
        law=memory.SparseSignLaw(texts,previous.ALPHABET,audit)
        params=gate["results"]["views"][view]["parameters"][str(fold)]["SPAN"]
        assert 0<params["onset"]<1 and 0<params["persistence"]<1 and params["steps"]==12
        laws[fold]=law,stock,params
        info[str(fold)]=dict(train=train,held=held,reserve=(fold+1)%5,
            stock_size=len(stock),stock_sha256=digest(sorted(stock)),fit_records=len(build),
            input_sha256=digest(texts),symbols=law.count,parameters=params)
        tables[str(fold)]=dict(spelling=law.export(),stock=sorted(stock))
        budget()
    return laws,info,tables

def generation(pages,mapping,selected,cache,law,stock,params,seed,audit,budget):
    result={}
    for mi,model in enumerate(MODELS):
        cohorts=[]
        for draw in range(19):
            output=[]
            texts=[]
            for pi,p in enumerate(selected):
                rng=Random(seed+1000000*mi+10000*pi+draw)
                own=([],0)
                generated=[]
                other=mapping[p]
                for j,record in enumerate(pages[p]):
                    opposite=cache[other][min(j,len(pages[other]))]
                    pools=matched(own,opposite)
                    assert own[1]==cache[p][j][1]
                    expected=min(512,cache[p][j][1],opposite[1])
                    assert len(pools[0])==len(pools[1])==expected
                    source=[] if mi==0 else pools[mi-1]
                    text=memory.draw_line(len(record["text"]),source,law,
                        params["onset"],params["persistence"],False,rng,audit)
                    assert len(text)==len(record["text"])
                    generated.append(text)
                    texts.append(text)
                    if audit:
                        bank=deque(own[0],maxlen=512)
                        bank.extend((c,i+1<len(text)) for i,c in enumerate(text))
                        own=list(bank),own[1]+len(text)
                    else:
                        own=memory.extend_pool(own[0],text),own[1]+len(text)
                    budget()
                output.append([p,generated])
            cohorts.append(dict(sha256=digest(output),moments=previous.moments(texts,stock)))
        result[model]=cohorts
    return dict(seed=seed,models=result)

def group_record(pages,mapping,selected,cache,law,stock,params,seed,audit,budget):
    totals={p:np.zeros(3) for p in PANELS}
    sizes=Counter()
    counts=Counter(lines=0,words=0,symbols=0,responsive=0,nonempty=0)
    proof=[]
    texts=[]
    for p in selected:
        other=mapping[p]
        for j,record in enumerate(pages[p]):
            text=record["text"]
            pools=matched(cache[p][j],cache[other][min(j,len(pages[other]))])
            assert len(pools[0])==len(pools[1])
            variable=bool(pools[0]) and Counter(c for c,_ in pools[0])!=Counter(c for c,_ in pools[1])
            counts.update(lines=1,words=len(text.split(" ")),symbols=len(text),
                responsive=variable,nonempty=bool(pools[0]))
            q=law.path(text)
            increments=[np.log2(q)]
            for pool in pools:
                bits,_=previous.span.filter_line(text,q,pool,law.alphabet,
                    params["onset"],params["persistence"],False,audit)
                increments.append(bits)
            increments=np.array(increments)
            total= increments.sum(axis=1)
            classes,parts=previous.word_blocks(text,increments,stock)
            assert np.max(np.abs(total-np.array(parts["UNFAMILIAR"])-np.array(parts["FAMILIAR"])))<1e-9
            totals["FULL"]+=total
            sizes["FULL"]+=len(text)
            for panel in PANELS[1:]:
                totals[panel]+=parts[panel]
                sizes[panel]+=classes.get(panel,0)
            proof.append([p,record["locus"],other,j,len(pools[0]),variable,*map(digest,pools)])
            texts.append(text)
            budget()
    return dict(counts=dict(counts),panels={p:dict(n=sizes[p],sums=totals[p].tolist()) for p in PANELS},
        source_proof_sha256=digest(proof),observed=previous.moments(texts,stock),
        generation=generation(pages,mapping,selected,cache,law,stock,params,seed,audit,budget))

def assess(book,panel,support,view_index,audit):
    cells={g:r for g,r in book.items() if r["panels"][panel]["n"]}
    n=sum(r["panels"][panel]["n"] for r in cells.values())
    ready=support["passes"] if panel=="FULL" else n>=150 and len(cells)>=15
    tests={}
    for ci,(name,a,b) in enumerate(CONTRASTS):
        values={g:(r["panels"][panel]["sums"][a]-r["panels"][panel]["sums"][b])/r["panels"][panel]["n"]
            for g,r in cells.items()}
        seed=2199000+1000*view_index+ci if panel=="FULL" else 2199100+1000*view_index+100*PANELS.index(panel)+ci
        tests[name]=previous.joint.memory.infer(values,seed,audit,.005 if panel=="FULL" else .02) if ready else dict(status="UNASSESSABLE")
    return dict(support=dict(n=n,groups=len(cells),passes=ready),tests=tests)

def generation_summary(book):
    result={}
    actual=np.mean([previous.moment_rates(row["observed"]) for _,row in sorted(book.items())],axis=0)
    for model in MODELS:
        draws=np.array([np.mean([previous.moment_rates(row["generation"]["models"][model][k]["moments"])
            for _,row in sorted(book.items())],axis=0) for k in range(19)])
        tests={}
        for j,(name,margin) in enumerate(zip(previous.METRICS,previous.TOLERANCES,strict=True)):
            lo,hi,mean=float(draws[:,j].min()),float(draws[:,j].max()),float(draws[:,j].mean())
            tests[name]=dict(actual=float(actual[j]),mean=mean,range=[lo,hi],margin=margin,
                passes=bool(lo<=actual[j]<=hi and abs(mean-actual[j])<=margin))
        result[model]=dict(joint=all(v["passes"] for v in tests.values()),tests=tests,
            zero_word_groups=[sum(r["generation"]["models"][model][k]["moments"][1]==0 for r in book.values()) for k in range(19)],
            zero_pair_groups=[sum(r["generation"]["models"][model][k]["moments"][3]==0 for r in book.values()) for k in range(19)])
    return result

def verdict(views):
    if any(not v["source_support"]["passes"] for v in views.values()):
        return "UNASSESSABLE_SPATIAL_SCOPE"
    tests=[v["panels"]["FULL"]["tests"] for v in views.values()]
    statuses=[t["SAME_OPPOSITE"]["status"] for t in tests]
    winner="SAME" if statuses==["POSITIVE"]*2 else "OPPOSITE" if statuses==["NEGATIVE"]*2 else None
    if winner:
        if all(t[winner+"_FRESH"]["status"]=="POSITIVE" for t in tests):
            joint=all(v["generation"][winner]["joint"] for v in views.values())
            return winner+"_FACE_PREFERRED_"+("JOINT_ADEQUATE" if joint else "PREDICTIVE_ONLY")
        return winner+"_FACE_PREFERRED_REFERENCE_CRITERION_NOT_MET"
    scope="SOURCE_SCOPE_EQUIVALENT" if statuses==["EQUIVALENT"]*2 else "OPEN_OR_MIXED"
    if all(t[m+"_FRESH"]["status"]=="NEGATIVE" for t in tests for m in MODELS[1:]):
        return "FRESH_PREFERRED_"+scope
    return scope

def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    material=previous.joint.grouped.input_rows(raw,entries,audit,budget)
    views,tables={},{}
    for vi,view in enumerate(VIEWS):
        records=previous.line_records(material[view])
        assert (len(records),len(material[view]))==((682,5000),(1575,12676))[vi] or owned
        pages,mapping=paired(records,split)
        assert mapping
        cache={p:prefixes(rows,audit) for p,rows in pages.items()}
        laws,info,tables[view]=fitted(records,view,audit,budget)
        groups=defaultdict(list)
        for p in sorted(mapping):
            groups[pages[p][0]["group"]].append(p)
        book={}
        for gi,(g,selected) in enumerate(sorted(groups.items())):
            fold=pages[selected[0]][0]["fold"]
            assert all(r["fold"]==fold and r["group"]==g for p in selected for r in pages[p])
            assert g in info[str(fold)]["held"] and g not in info[str(fold)]["train"]
            book[g]=group_record(pages,mapping,selected,cache,*laws[fold],
                219900000000+100000000000*vi+100000000*gi,audit,budget)
            checkpoint(dict(stage="SPATIAL_GROUP_COMPLETE",view=view,group=g,counts=book[g]["counts"]))
        responsive=sum(row["counts"]["responsive"] for row in book.values())
        variable_groups=sum(row["counts"]["responsive"]>0 for row in book.values())
        support=dict(responsive_records=responsive,responsive_groups=variable_groups,
            paired_records=sum(r["counts"]["lines"] for r in book.values()),paired_groups=len(book),
            paired_pages=len(mapping),passes=responsive>=200 and variable_groups>=20)
        coverage={p:dict(records=len(rows),words=sum(len(r["text"].split(" ")) for r in rows),
            counterpart=mapping.get(p),disposition="PAIRED" if p in mapping else "NO_RETAINED_SIMPLE_COUNTERPART")
            for p,rows in sorted(pages.items())}
        panels={p:assess(book,p,support,vi,audit) for p in PANELS}
        views[view]=dict(frames=records,coverage=coverage,source_support=support,fits=info,ledger=book,
            panels=panels,generation=generation_summary(book))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,
        protected_access=False,conditional_counterpart_text_supplied=True,
        unconditional_joint_leaf_density=False,parameter_witness_sha256=base.sha(GATE)),tables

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
                role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw=markers.edits.read_archive(path,expected,True)
            result,tables=evaluate(raw,split,folds,audit,budget,checkpoint,owned)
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
    rows=list(previous.joint.grouped.owned_records())
    split=deepcopy(rows[0][1])
    folds=dict(rows[0][2])
    for g,spec in split.items():
        if spec["split"]=="train":
            spec["pages"]=[g+"r",g+"v"]
    path=out+"/invented.jsonl.gz"
    with gzip.open(ROOT/path,"xb") as stream:
        for original,_,_ in rows:
            row=dict(original)
            if row.get("split")=="train":
                g=row["folio_group"]
                ordinal=int(row["locus_id"].rsplit(".",1)[1])
                side="r" if ordinal%2 else "v"
                row["locus_id"]=g+side+"."+str((ordinal+1)//2)
            stream.write(encode(row))
    return path,base.sha(path),split,folds

def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        assert base.load(OUT+"/preparation/spatial_qualification.json")["status"]=="PASS"
        path,expected,split,folds=fixture(out)
        base.write(out+"/invented_layout.json",dict(split=split,folds=folds))
        run_once(path,expected,split,folds,out,False,"0"*40,True)
        previous.joint.verify_producer_receipt(out,"0"*40,path)
        receipt=run_once(path,expected,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(v["source_support"]["passes"] for v in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),
            source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,complete=receipt,
        checks=["complete role-first source and strict counterpart schema","matched address budgets and source barriers",
            "off-group fits and unchanged native parameters","complete conditional scores, generations and finalizers"]))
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
