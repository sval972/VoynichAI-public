"""Test conditional source-span gains where exact earlier-word recall has zero support."""
from collections import Counter,defaultdict
from hashlib import sha256
from math import fsum,log2
from pathlib import Path
import json,subprocess,sys,time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2200 as previous

base,page,encode=previous.base,previous.page,previous.encode
SOURCE={"results/E2200/producer.json.gz":"2fb6c1a19737f34e1d79358d813a425ca7be09b360b4712aac06845f91c6e1c8"}
OUT="results/E2201"
REG="data/metadata/E2201_registration.json"
CODE="tools/E2201.py"
PROTOCOL="experiments/E2201_RETAINED_WORD_AVAILABILITY_PROTOCOL.md"
HARD_SECONDS=180
VIEWS=previous.VIEWS
MODELS=previous.MODELS
PANELS=("ABSENT_UNFAMILIAR_HEADED","ABSENT_FAMILIAR_HEADED",
    "PRESENT_UNFAMILIAR_HEADED","PRESENT_FAMILIAR_HEADED","NO_HEAD","FINAL","ALL_NONFINAL")
CONTRASTS=(("HYBRID_ROW",3,1),("SPAN_FRESH",2,0),("HYBRID_SPAN",3,2))

def digest(value):
    return sha256(encode(value)).hexdigest()

def partition(absent,unfamiliar,headed,final):
    if final:
        return "FINAL"
    if not headed:
        return "NO_HEAD"
    return ("ABSENT" if absent else "PRESENT")+"_"+("UNFAMILIAR" if unfamiliar else "FAMILIAR")+"_HEADED"

def group_record(records,law,stock,params,audit,budget):
    pages=defaultdict(list)
    for record in records:
        pages[record["page"]].append(record)
    panels={p:dict(n=0,block=np.zeros(4),first=np.zeros(4),remainder=np.zeros(4)) for p in PANELS}
    full=np.zeros(4)
    ledger=[]
    proofs=[]
    for p,members in sorted(pages.items()):
        learned=previous.models.AdaptiveRows(law,audit)
        bank=Counter()
        heads=Counter()
        pool=[]
        row_sum=[]
        for record in members:
            text=record["text"]
            fixed=law.path(text)
            adaptive=learned.path(text)
            rows=[np.log2(fixed),np.log2(adaptive)]
            for q in (fixed,adaptive):
                increments,_=previous.previous.span.filter_line(text,q,pool,law.alphabet,
                    params["onset"],params["persistence"],False,audit)
                rows.append(increments)
            increments=np.array(rows)
            full+=increments.sum(axis=1)
            row_sum.extend(map(log2,adaptive))
            offset=0
            words=text.split(" ")
            for wi,word in enumerate(words):
                final=wi+1==len(words)
                stop=offset+len(word)+(not final)
                block=increments[:,offset:stop].sum(axis=1)
                first=increments[:,offset]
                remainder=increments[:,offset+1:stop].sum(axis=1)
                assert np.max(np.abs(block-first-remainder))<1e-10
                name=partition(bank[word]==0,word not in stock,heads[word[0]]>0,final)
                selected=[name]+([] if final else ["ALL_NONFINAL"])
                for panel in selected:
                    entry=panels[panel]
                    entry["n"]+=1
                    entry["block"]+=block
                    entry["first"]+=first
                    entry["remainder"]+=remainder
                ledger.append(dict(page=p,locus=record["locus"],source_word_index=record["source_word_indices"][wi],
                    word=word,offset=offset,stop=stop,final=final,unfamiliar=word not in stock,
                    prior_word_occurrences=bank[word],prior_head_occurrences=heads[word[0]],
                    prior_words=sum(bank.values()),prior_types=len(bank),panel=name,
                    block=block.tolist(),first=first.tolist(),remainder=remainder.tolist()))
                bank[word]+=1
                heads[word[0]]+=1
                offset=stop
            assert offset==len(text)
            proofs.append([p,record["locus"],len(pool),digest(pool)])
            pool=previous.models.spans.extend_pool(pool,text)
            budget()
        assert abs(learned.collapsed_bits()-fsum(row_sum))<1e-9
    total_words=len(ledger)
    assert sum(panels[p]["n"] for p in PANELS[:-1])==total_words
    assert np.max(np.abs(sum(panels[p]["block"] for p in PANELS[:-1])-full))<1e-9
    return dict(lines=len(records),symbols=sum(len(r["text"]) for r in records),words=total_words,
        full=full.tolist(),word_ledger=ledger,source_proof_sha256=digest(proofs),
        panels={p:{k:v.tolist() if isinstance(v,np.ndarray) else v for k,v in t.items()} for p,t in panels.items()})

def assess(book,panel,vi,audit):
    cells={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    n=sum(r["n"] for r in cells.values())
    ready=n>=150 and len(cells)>=20
    tests={}
    for ci,(name,a,b) in enumerate(CONTRASTS):
        values={g:(r["remainder"][a]-r["remainder"][b])/r["n"] for g,r in cells.items()}
        seed=2201000+1000*vi+100*PANELS.index(panel)+ci
        tests[name]=previous.previous.joint.memory.infer(values,seed,audit,.02) if ready else dict(status="UNASSESSABLE")
    descriptive={kind:{name:fsum((r[kind][a]-r[kind][b])/r["n"] for r in cells.values())/len(cells) if cells else None
        for name,a,b in CONTRASTS} for kind in ("block","first")}
    return dict(support=dict(n=n,groups=len(cells),passes=ready),tests=tests,descriptive_equal_group=descriptive)

def verdict(views):
    panels=[v["panels"][PANELS[0]] for v in views.values()]
    if not all(p["support"]["passes"] for p in panels):
        return "UNASSESSABLE_ABSENT_WORDS"
    statuses=[p["tests"]["HYBRID_ROW"]["status"] for p in panels]
    if statuses==["POSITIVE"]*2:
        return "SOURCE_UNAVAILABLE_INCREMENT"
    if statuses==["NEGATIVE"]*2:
        return "ABSENT_WORD_INCREMENT_NEGATIVE"
    if statuses==["EQUIVALENT"]*2:
        return "ABSENT_WORD_INCREMENT_WITHIN_MARGIN"
    return "OPEN_OR_MIXED"

def full_assessment(book,vi,audit):
    original={g:dict(counts=dict(lines=r["lines"]),panels=dict(FULL=dict(n=r["symbols"],sums=r["full"])))
        for g,r in book.items()}
    return previous.assess(original,"FULL",vi,audit)

def evaluate(archive,split,folds,audit,budget,checkpoint,owned):
    frames=previous.projected(archive,split,folds,owned)
    views,tables={},{}
    gate=base.load(previous.GATE)
    for vi,view in enumerate(VIEWS):
        records=frames[view]
        laws,info,tables[view]=previous.spatial.fitted(records,view,audit,budget)
        groups=defaultdict(list)
        for record in records:
            groups[record["group"]].append(record)
        book={}
        for g,members in sorted(groups.items()):
            fold=members[0]["fold"]
            assert g in info[str(fold)]["held"] and g not in info[str(fold)]["train"]
            book[g]=group_record(members,*laws[fold],audit,budget)
            checkpoint(dict(stage="WORD_AVAILABILITY_GROUP_COMPLETE",view=view,group=g,words=book[g]["words"]))
        panels={p:assess(book,p,vi,audit) for p in PANELS}
        invariant=None
        if not owned:
            original=base.load("data/metadata/E2200_closure.json")["results"]["views"][view]
            expected=original["panels"]["FULL"]
            current=full_assessment(book,vi,audit)
            delta=page.finalize.__globals__["common"].lifecycle.comparelib.strict_compare(current,expected)[0]
            assert delta<1e-9
            assert sum(r["words"] for r in book.values())==(5000,12676)[vi]
            invariant=dict(original_full_six_contrast_maximum_error=delta,original_word_count_identical=True)
        views[view]=dict(frames=records,fits=info,ledger=book,panels=panels,original_full_invariance=invariant)
    return dict(outcome=verdict(views),views=views,source_policy_counts=archive["source_policy_counts"],
        protected_access=False,source_role="DERIVED_E2200_ALL_TRAIN_FRAMES",
        original_archive_statistics_decoded_but_unused=True,parameter_witness_sha256=base.sha(previous.GATE)),tables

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
                role="OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2200_ALL_TRAIN_FRAMES"))
            consumed.append(path)
            result,tables=evaluate(previous.read_archive(path,expected),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<16*1024**2 and len(encode(tables))<8*1024**2
        base.write(out+"/"+phase+"_model_tables.json.gz",tables,True)
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(out+"/"+phase+"_original_failure.json",dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,
            seconds=time.monotonic()-start,peak_working_set_bytes=peak))
        raise

def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        assert base.load(OUT+"/preparation/kernel_qualification.json")["status"]=="PASS"
        path,expected,split,folds=previous.fixture(out)
        base.write(out+"/invented_layout.json",dict(split=split,folds=folds))
        run_once(path,expected,split,folds,out,False,"0"*40,True)
        previous.previous.joint.verify_producer_receipt(out,"0"*40,path)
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
        previous.previous.joint.verify_producer_receipt(OUT,freeze,path)
    split,folds=previous.markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(path,expected,split,folds,OUT,audit,freeze)))

if __name__=="__main__":
    main()
