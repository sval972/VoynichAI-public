"""Causal whole-word recall and coherent pieces on complete accepted records."""
from collections import Counter,defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
from random import Random
import ctypes
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2194 as previous
from tools import E2195_words as words

base,page,encode,markers=previous.base,previous.page,previous.encode,previous.markers
joint=previous.joint
SOURCE,VIEWS=previous.SOURCE,previous.VIEWS
OUT="results/E2195"
REG="data/metadata/E2195_registration.json"
PROTOCOL="experiments/E2195_CAUSAL_PIECE_WORD_PROTOCOL.md"
CODE="tools/E2195.py"
HARD_SECONDS=1200
MODELS=("GLOBAL","PAGE","WHOLE","LOCAL","PARTS")
GENERATORS=MODELS[1:]
PANELS=("FULL","NEW_FORM","UNFAMILIAR","FAMILIAR")
CONTRASTS=(("PARTS_LOCAL",4,3),("PARTS_WHOLE",4,2),("PARTS_PAGE",4,1),
           ("WHOLE_PAGE",2,1),("LOCAL_PAGE",3,1),("PAGE_GLOBAL",1,0))
ALPHABET=tuple(sorted(set(previous.joint.grouped.ALPHABET)|{" "}))
DRAWS=19
MAX_RECORD=4096
METRICS=("SYMBOLS_PER_RECORD","WORDS_PER_RECORD","UNFAMILIAR","EXACT_PAIR","DISTINCT_PAIR")


def full_records(material,entries,view):
    records=previous.line_records(material)
    for row in records:
        original=entries[view][row["locus"]]
        tokens=original["tokens"]
        assert (original["page"],original["group"],original["fold"])==(row["page"],row["group"],row["fold"])
        assert row["text"]==" ".join(tokens[1:])
        assert row["source_word_indices"]==list(range(1,len(tokens)))
        assert len(tokens)>=3 and words.END not in "".join(tokens)
        row["text"]=" ".join(tokens)
        row["source_word_indices"]=list(range(len(tokens)))
        row["original_tokens_sha256"]=sha256(encode(tokens)).hexdigest()
        row["original_unit_counts"]=original["counts"]
    return records


def prepare(records,law,stock,budget):
    """Freeze each causal source before its target event."""
    cases=[]
    page_states={}
    styles={}
    for row in records:
        p=row["page"]
        if p not in page_states:
            page_states[p]=dict(bank=Counter(),heads=Counter(),symbols=[])
            styles[p]=words.PageLaw(law)
        state=page_states[p]
        style=styles[p]
        matrix=style.matrix()
        global_matrix=law.p,law.end_p
        context=law.start,law.start
        record_meta=dict(locus=row["locus"],source_symbols=len(state["symbols"]),
            triple_sha256=sha256(style.counts.tobytes()).hexdigest(),
            ending_sha256=sha256(style.end_counts.tobytes()).hexdigest())
        original=row["text"].split(" ")
        for j,word in enumerate(original):
            delimiter=words.END if j==len(original)-1 else " "
            allow_end=j>=2
            q,boundary,following=style.event(word,delimiter,context,matrix,allow_end)
            global_q,_,_=style.event(word,delimiter,context,global_matrix,allow_end)
            count=state["bank"][word]
            head_count=state["heads"][word[0]]
            case=dict(group=row["group"],page=p,locus=row["locus"],i=j,word=word,
                event=word+delimiter,q=q,index=law.index,global_log=fsum(np.log2(global_q)),
                base_log=fsum(np.log2(q)),boundary_probability=boundary,
                count=count,head_count=head_count,pool=words.source_arrays(state["symbols"],style),
                source_window="".join(state["symbols"][-words.ADDRESS_CAP:]),
                source_words=int(state["bank"].total()),source_symbols=len(state["symbols"]),
                fit_unfamiliar=word not in stock,new_page=count==0,
                new_form=word not in stock and count==0 and head_count>0,
                record_meta=record_meta if j==0 else None)
            assert np.min(q)>0
            cases.append(case)
            state["bank"][word]+=1
            state["heads"][word[0]]+=1
            state["symbols"].extend(word+delimiter)
            context=following
        style.observe(row["text"]+words.END)
        budget()
    return cases


def observed_moments(texts,stock):
    total=[0]*7
    for text in texts:
        assert text.endswith(words.END) and text.count(words.END)==1
        body=text[:-1]
        tokens=body.split(" ")
        assert len(tokens)>=3 and all(tokens)
        pairs=exact=distinct=0
        for j,w in enumerate(tokens):
            for u in tokens[:j]:
                pairs+=1
                exact+=w==u
                distinct+=len(w)==len(u) and sum(a!=b for a,b in zip(w,u))==1
        values=(1,len(text),len(tokens),sum(w not in stock for w in tokens),pairs,exact,distinct)
        total=[a+b for a,b in zip(total,values,strict=True)]
    return total


def rates(moment):
    records,symbols,n,unfamiliar,pairs,exact,distinct=moment
    assert records and min(moment)>=0 and n>=3*records and unfamiliar<=n and exact+distinct<=pairs
    return symbols/records,n/records,unfamiliar/n,exact/pairs if pairs else 0.,distinct/pairs if pairs else 0.


def score_group(records,cases,law,stock,parameters,seed,audit,budget):
    totals={p:np.zeros(5) for p in PANELS}
    sizes=Counter()
    census=Counter(records=len(records),words=len(cases),symbols=0,empty_bank=0,
                   unmatched_head=0,new_page=0,new_form=0,source_truncated=0)
    rows=[]
    short_difference=0.
    for j,case in enumerate(cases):
        pair=parameters["PAIR"]
        parts,_=words.parts_filter(case["event"],case["q"],case["pool"],pair["onset"],pair["persistence"],
                                   law.index,audit)
        local,_=words.parts_filter(case["event"],case["q"],case["pool"],pair["onset"],pair["persistence"],
                                   law.index,audit,redraw=True)
        whole,_,_=words.whole_density(case["base_log"],case["q"][0],case["boundary_probability"],
            case["count"],case["head_count"],parameters["WHOLE"]["onset"])
        difference=abs(fsum(parts[:3])-fsum(local[:3]))
        assert difference<1e-9
        short_difference=max(short_difference,difference)
        value=[case["global_log"],case["base_log"],whole,fsum(local),fsum(parts)]
        assert max(value)<=1e-9
        if case["head_count"] and not case["count"]:
            assert abs(whole-case["base_log"]-np.log2(1-parameters["WHOLE"]["onset"]))<1e-9
        totals["FULL"]+=value
        sizes["FULL"]+=len(case["event"])
        label="UNFAMILIAR" if case["fit_unfamiliar"] else "FAMILIAR"
        totals[label]+=value
        sizes[label]+=1
        if case["new_form"]:
            totals["NEW_FORM"]+=value
            sizes["NEW_FORM"]+=1
        census["symbols"]+=len(case["event"])
        census["empty_bank"]+=case["source_words"]==0
        census["unmatched_head"]+=case["head_count"]==0
        census["new_page"]+=case["new_page"]
        census["new_form"]+=case["new_form"]
        census["source_truncated"]+=case["source_symbols"]>words.ADDRESS_CAP
        rows.append(dict(locus=case["locus"],i=case["i"],symbols=len(case["event"]),
            count=case["count"],head_count=case["head_count"],source_words=case["source_words"],
            source_symbols=case["source_symbols"],pool_sha256=sha256(encode(case["source_window"])).hexdigest(),
            first_probability=float(case["q"][0]),boundary_probability=case["boundary_probability"],
            fit_unfamiliar=case["fit_unfamiliar"],new_page=case["new_page"],new_form=case["new_form"],
            scores=value,record_meta=case["record_meta"]))
        if j%64==0:
            budget()
    observed=observed_moments([r["text"]+words.END for r in records],stock)
    assert observed[:3]==[len(records),census["symbols"],len(cases)]
    return dict(counts=dict(census),panels={p:dict(n=sizes[p],sums=list(totals[p])) for p in PANELS},
        records=records,word_scores=rows,observed=observed,max_short_prefix_difference=short_difference,
        generation=generate_group(records,law,stock,parameters,seed,budget))


def generate_group(records,law,stock,parameters,seed,budget):
    generated={}
    for mi,model in enumerate(GENERATORS):
        cohorts=[]
        for draw in range(DRAWS):
            rng=Random(seed+100000*mi+draw)
            states={}
            strings=[]
            complete=True
            censored_record=None
            for ri,record in enumerate(records):
                p=record["page"]
                if p not in states:
                    states[p]=dict(style=words.PageLaw(law),bank=Counter(),heads=Counter(),symbols=[])
                state=states[p]
                style=state["style"]
                matrix=style.matrix()
                context=law.start,law.start
                emitted=""
                word_number=0
                params=parameters["WHOLE"] if model=="WHOLE" else parameters["PAIR"]
                while True:
                    pool=words.source_arrays(state["symbols"],style) if model in ("LOCAL","PARTS") else (
                        np.array([],dtype=np.intp),np.array([],dtype=bool))
                    word,delimiter,context,censored=words.draw_word(model,pool,state["bank"],style,matrix,
                        context,params,rng,MAX_RECORD-len(emitted),allow_end=word_number>=2,head_counts=state["heads"])
                    if censored:
                        emitted+=word
                        strings.append(emitted)
                        complete=False
                        censored_record=ri
                        break
                    emitted+=word+delimiter
                    state["bank"][word]+=1
                    state["heads"][word[0]]+=1
                    state["symbols"].extend(word+delimiter)
                    word_number+=1
                    budget()
                    if delimiter==words.END:
                        assert word_number>=3 and len(emitted)<=MAX_RECORD
                        break
                if not complete:
                    break
                strings.append(emitted)
                style.observe(emitted)
            if complete:
                assert len(strings)==len(records)
                moments=observed_moments(strings,stock)
            else:
                moments=None
            cohorts.append(dict(complete=complete,censored_record=censored_record,strings=strings,moments=moments,
                retired_records=len(records)-len(strings),sha256=sha256(encode(strings)).hexdigest()))
        generated[model]=cohorts
    return dict(seed=seed,draws=DRAWS,models=generated)


def assess(book,panel,seed,audit):
    cells={g:r for g,r in book.items() if r["panels"][panel]["n"]}
    n=sum(r["panels"][panel]["n"] for r in cells.values())
    records=sum(r["counts"]["records"] for r in cells.values())
    if panel=="FULL":
        ready=records>=200 and len(cells)>=20
    else:
        ready=n>=150 and len(cells)>=(20 if panel=="NEW_FORM" else 15)
    tests={}
    for j,(name,a,b) in enumerate(CONTRASTS):
        values={g:(r["panels"][panel]["sums"][a]-r["panels"][panel]["sums"][b])/r["panels"][panel]["n"]
                for g,r in cells.items()}
        tests[name]=previous.joint.memory.infer(values,seed+j,audit,.005 if panel=="FULL" else .02) if ready else dict(status="UNASSESSABLE")
    return dict(support=dict(n=n,records=records,groups=len(cells),passes=ready),tests=tests)


def generation_summary(book):
    actual=np.mean([rates(r["observed"]) for r in book.values()],axis=0)
    margins=(.1*float(actual[0]),.2,.02,.002,.005)
    models={}
    for model in GENERATORS:
        censored=[sum(not r["generation"]["models"][model][draw]["complete"] for r in book.values()) for draw in range(DRAWS)]
        if any(censored):
            models[model]=dict(complete=False,censored_groups=censored,joint=False,
                              tests={name:dict(status="UNASSESSABLE_CENSORED",actual=float(actual[j])) for j,name in enumerate(METRICS)})
            continue
        predicted=np.array([np.mean([rates(r["generation"]["models"][model][draw]["moments"]) for r in book.values()],axis=0) for draw in range(DRAWS)])
        tests={}
        for j,name in enumerate(METRICS):
            lo,hi,mean=float(predicted[:,j].min()),float(predicted[:,j].max()),float(predicted[:,j].mean())
            tests[name]=dict(actual=float(actual[j]),mean=mean,range=[lo,hi],margin=margins[j],
                            passes=bool(lo<=actual[j]<=hi and abs(mean-actual[j])<=margins[j]))
        models[model]=dict(complete=True,censored_groups=censored,joint=all(t["passes"] for t in tests.values()),tests=tests)
    return models


def verdict(views):
    primary=[v["panels"]["NEW_FORM"]["tests"] for v in views.values()]
    if any(t["PARTS_PAGE"]["status"]=="UNASSESSABLE" for t in primary):
        return "UNASSESSABLE_NEW_FORM"
    if all(t[name]["status"]=="POSITIVE" for t in primary for name in ("PARTS_PAGE","PARTS_WHOLE","PARTS_LOCAL")):
        guard=True
        for v in views.values():
            for name in ("PARTS_PAGE","PARTS_WHOLE","PARTS_LOCAL"):
                test=v["panels"]["FULL"]["tests"][name]
                guard &= test["status"]!="UNASSESSABLE" and min(test["effect"]["range"][0],test["effect"]["deletion"][0])>-.005
        if not guard:
            return "PARTS_NEW_GAIN_FULL_GUARD_FAILS"
        if any(not v["generation"]["PARTS"]["complete"] for v in views.values()):
            return "PARTS_PREDICTIVE_GENERATION_INCOMPLETE"
        return "PARTS_JOINT_ADEQUATE" if all(v["generation"]["PARTS"]["joint"] for v in views.values()) else "PARTS_PREDICTIVE_ONLY"
    if all(t["PARTS_LOCAL"]["status"]=="EQUIVALENT" for t in primary):
        return "LOCAL_COHERENCE_EQUIVALENT"
    if all(t["PARTS_PAGE"]["status"]=="NEGATIVE" for t in primary):
        return "PAGE_PREFERRED_ON_NEW_FORMS"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    material=previous.joint.grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,view in enumerate(VIEWS):
        records=full_records(material[view],entries,view)
        assert len(records)==(682,1575)[vi]
        assert sum(len(r["text"].split(" ")) for r in records)==(5682,14251)[vi]
        groups=defaultdict(list)
        for r in records:
            groups[r["group"]].append(r)
        fits,book={},{}
        for fold in range(5):
            reserve=(fold+1)%5
            train={g for g in groups if folds[g] not in (fold,reserve)}
            cal={g for g in groups if folds[g]==reserve}
            held={g for g in groups if folds[g]==fold}
            assert train and cal and held and not (train&cal or train&held or cal&held)
            build=[r["text"] for r in records if r["group"] in train]
            stock={w for text in build for w in text.split(" ")}
            law=words.RecordLaw(build,ALPHABET,audit)
            calibration=prepare([r for r in records if r["group"] in cal],law,stock,budget)
            checkpoint(dict(stage="BEFORE_SHARED_FIT",view=view,fold=fold))
            pair=words.fit(calibration,"PAIR",audit,budget)
            checkpoint(dict(stage="BEFORE_WHOLE_FIT",view=view,fold=fold))
            whole=words.fit(calibration,"WHOLE",audit,budget)
            parameters=dict(PAIR=pair,WHOLE=whole)
            fits[str(fold)]=dict(train=sorted(train),cal=sorted(cal),held=sorted(held),parameters=parameters,
                fit_symbols=law.count,end_opportunities=int(law.end_counts.sum()),end_events=int(law.end_counts[:,:,1].sum()),
                stock_sha256=sha256(encode(sorted(stock))).hexdigest())
            del calibration
            checkpoint(dict(stage="FIT_SEALED",view=view,fold=fold))
            for g in sorted(held):
                cases=prepare(groups[g],law,stock,budget)
                book[g]=score_group(groups[g],cases,law,stock,parameters,
                    219500000+1000000*vi+10000*fold+sorted(groups).index(g),audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=view,fold=fold,group=g,
                    symbols=book[g]["counts"]["symbols"],words=book[g]["counts"]["words"]))
        assert set(book)==set(groups)
        panels={p:assess(book,p,2195000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)}
        views[view]=dict(records=len(records),words=sum(r["counts"]["words"] for r in book.values()),
                        ledger=book,fits=fits,panels=panels,generation=generation_summary(book))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


class MemoryCounters(ctypes.Structure):
    _fields_=[("cb",ctypes.c_ulong),("PageFaultCount",ctypes.c_ulong),
        *[(name,ctypes.c_size_t) for name in ("PeakWorkingSetSize","WorkingSetSize",
        "QuotaPeakPagedPoolUsage","QuotaPagedPoolUsage","QuotaPeakNonPagedPoolUsage",
        "QuotaNonPagedPoolUsage","PagefileUsage","PeakPagefileUsage")]]


def current_memory():
    counters=MemoryCounters()
    counters.cb=ctypes.sizeof(counters)
    handle=ctypes.windll.kernel32.GetCurrentProcess
    handle.restype=ctypes.c_void_p
    assert ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(handle()),ctypes.byref(counters),counters.cb)
    return counters.WorkingSetSize


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak,current_memory())
        if peak >= 768*1024**2 or time.monotonic()-start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as stream:
            def checkpoint(row):
                stream.write(encode(row))
                stream.flush()
                assert stream.tell()<8*1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json",dict(
                path=path,sha256=digest,role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path,digest,True)
            result = evaluate(raw,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<32*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(
            freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
            remaining_passes_retired=True,elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise

def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        check=base.load(OUT+"/preparation/word_qualification_v7.json")
        assert check["status"]=="PASS" and check["hidden_path_checks"]==9072
        assert check["first_three_prefixes_matched"] and check["whole_absence_bound"]
        assert base.load(OUT+"/preparation/caching_equivalence.json")["status"]=="PASS"
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as stream:
            for row,split,folds in joint.grouped.owned_records():
                stream.write(encode(row))
        digest=base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        joint.verify_producer_receipt(out,"0"*40,p)
        receipt=run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(v["panels"]["FULL"]["support"]["passes"] for v in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,finite_checks=9072,
        checks=["full original strict records and first words at exact original identities",
                "unknown record length and count with separate eligible ending process",
                "common first letter and first three PARTS/LOCAL prefix likelihoods",
                "WHOLE absent-source ceiling and symmetric shared calibrated continuations",
                "nineteen complete generated causal page cohorts or explicit retained censoring"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(
        ["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    split,folds=markers.aligned.edit.coverage.setup.layout_metadata()
    audit="--audit" in sys.argv
    phase="auditor" if audit else "producer"
    assert not (ROOT/OUT/f"{phase}_started.json").exists()
    path,digest=next(iter(SOURCE.items()))
    if audit:
        joint.verify_producer_receipt(OUT,freeze,path)
    print(json.dumps(run_once(path,digest,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
