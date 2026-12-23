"""Paired known-source expansion under frozen native-rate span diagnostics."""
from collections import Counter,defaultdict,deque
from hashlib import sha256
from math import fsum,log2
from pathlib import Path
from random import Random
from unicodedata import category
import ctypes,gzip,io,json,subprocess,sys,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1800))
from tools import E1265 as intake
from tools import E2194 as previous
from tools import E2197_mixture as mixing
from tools import E2198_span as span
base,page,encode=previous.base,previous.page,previous.encode
SOURCE=intake.historical.SOURCE
SOURCES={SOURCE:intake.historical.DIGEST,intake.RUNS:intake.SOURCES[intake.RUNS]}
OUT="results/E2198"
REG="data/metadata/E2198_registration.json"
PROTOCOL="experiments/E2198_HISTORICAL_SPAN_EXPANSION_PROTOCOL.md"
CODE="tools/E2198.py"
GATE="data/metadata/E2194_closure.json"
HARD_SECONDS=1500
FORMS=("facs","dipl")
MODEL_NAMES=("FRESH","ZL_SPAN","ZL_BOUNDED","IT_SPAN","IT_BOUNDED")
PANELS=("ALL_WORDS","UU","CHANGED","UU_SAME_WIDTH","FF")
CONTRASTS=(("ZL_SPAN_FRESH",1,0),("ZL_BOUNDED_FRESH",2,0),("ZL_SPAN_BOUNDED",1,2),
           ("IT_SPAN_FRESH",3,0),("IT_BOUNDED_FRESH",4,0),("IT_SPAN_BOUNDED",3,4))
DRAWS=19

class MemoryCounters(ctypes.Structure):
    _fields_=[("cb",ctypes.c_ulong),("PageFaultCount",ctypes.c_ulong),
        *[(name,ctypes.c_size_t) for name in ("PeakWorkingSetSize","WorkingSetSize",
        "QuotaPeakPagedPoolUsage","QuotaPagedPoolUsage","QuotaPeakNonPagedPoolUsage",
        "QuotaNonPagedPoolUsage","PagefileUsage","PeakPagefileUsage")]]


def memory_probe():
    counters=MemoryCounters()
    counters.cb=ctypes.sizeof(counters)
    current=ctypes.windll.kernel32.GetCurrentProcess
    current.restype=ctypes.c_void_p
    handle=ctypes.c_void_p(current())
    def sample():
        assert ctypes.windll.psapi.GetProcessMemoryInfo(handle,ctypes.byref(counters),counters.cb)
        return counters.WorkingSetSize
    return sample

def digest(value):
    return sha256(encode(value)).hexdigest()

def encode_word(word):
    assert word and "\x00" not in word
    return word.replace(" ","\x00")

def source_stream(path,expected,consumed,journal):
    assert path not in consumed
    journal(path,expected)
    blob=(ROOT/path).read_bytes()
    assert len(blob)<=32*1024**2 and sha256(blob).hexdigest()==expected
    def lines():
        total=0
        with gzip.GzipFile(fileobj=io.BytesIO(blob)) as stream:
            for line in stream:
                total+=len(line)
                assert len(line)<=1024**2 and total<=256*1024**2
                yield line
    return lines()

def project(alignment,runs,audit,budget,owned):
    records,provenance=intake.paired_runs(alignment,runs,audit,budget,not owned)
    frames=defaultdict(list)
    counts=Counter()
    internal=Counter()
    alphabet={" "}
    short=[]
    for order,row in enumerate(records):
        pairs=[]
        for a,b in zip(row["forms"]["facs"],row["forms"]["dipl"],strict=True):
            a,b="".join(a),"".join(b)
            assert "\x00" not in a+b
            pairs.append((a,b))
        counts["all_runs"]+=1
        counts["all_words"]+=len(pairs)
        if len(pairs)<3:
            short.append([row["run"],len(pairs),digest(row["ids"])])
            counts["short_runs"]+=1
            counts["short_words"]+=len(pairs)
            continue
        encoded=[]
        for a,b in pairs[1:]:
            internal["facs"]+=" " in a
            internal["dipl"]+=" " in b
            pair=[encode_word(a),encode_word(b)]
            encoded.append(pair)
            alphabet.update("".join(pair))
        frames[row["page"]].append(dict(run=row["run"],order=order,fold=row["fold"],
            line_sha256=digest(row["line"]),source_ids_sha256=digest(row["ids"]),
            original_words=len(pairs),words=encoded))
        counts["runs"]+=1
        counts["words"]+=len(encoded)
    assert (counts["all_runs"],counts["all_words"])==(11347,59158) or owned
    assert (counts["runs"],counts["words"])==(7985,46176) or owned
    reasons=Counter(row["reason"] for row in provenance["excluded"])
    info=dict(counts=dict(counts),source_statuses=provenance["statuses"],original_pages=provenance["original_pages"],
        excluded_records=len(provenance["excluded"]),excluded_identity_sha256=digest(provenance["excluded"]),
        excluded_reasons=dict(reasons),short_run_disposition=short,
        internal_ascii_space_words=dict(internal),word_space_encoding="Original internal U+0020 to NUL, ordinary SPACE joins source words.")
    return dict(sorted(frames.items())),tuple(sorted(alphabet)),info

def parameters():
    gate=base.load(GATE)
    assert gate["status"]=="CLOSED" and gate["audit"]=="PASS" and gate["outcome"]=="SPAN_BOUNDED_EQUIVALENT"
    result=[]
    labels=[]
    for view in previous.VIEWS:
        for model in ("SPAN","BOUNDED"):
            for j in range(5):
                item=gate["results"]["views"][view]["parameters"][str(j)][model]
                assert item["steps"]==12 and 0<item["onset"]<1 and 0<item["persistence"]<1
                result.append(item)
                labels.append([view,model,j])
    return result,labels

def fit(frames,alphabet,audit,budget,checkpoint):
    laws={}
    evidence={}
    tables={}
    for fold in range(5):
        train={p for p,rows in frames.items() if rows[0]["fold"] not in (fold,(fold+1)%5)}
        held={p for p,rows in frames.items() if rows[0]["fold"]==fold}
        assert train and held and not train&held
        laws[fold]={}
        evidence[str(fold)]=dict(train=sorted(train),held=sorted(held),reserve=(fold+1)%5,forms={})
        tables[str(fold)]={}
        for fi,form in enumerate(FORMS):
            texts=[" ".join(pair[fi] for pair in row["words"]) for p in sorted(train) for row in frames[p]]
            stock={word for text in texts for word in text.split(" ")}
            law=span.SparseSignLaw(texts,alphabet,audit)
            laws[fold][form]=law,stock
            evidence[str(fold)]["forms"][form]=dict(symbols=law.count,records=len(texts),
                stock_size=len(stock),stock_sha256=digest(sorted(stock)),input_sha256=digest(texts))
            tables[str(fold)][form]=law.export()
        checkpoint(dict(stage="HISTORICAL_FITS_SEALED",fold=fold,train_events=len(train),held_events=len(held)))
        budget()
    return laws,evidence,tables

def moments(strings,stock):
    values=previous.moments(strings,stock)
    leading=sum(category(word[0]).startswith("M") for text in strings for word in text.split(" ") if word)
    return [*values,leading]

def generation(records,laws,params,seed,audit,budget):
    result={f:{} for f in FORMS}
    choices=[[Random(seed+9000000+100000*ri+k).randrange(5) for k in range(DRAWS)] for ri in range(2)]
    for fi,form in enumerate(FORMS):
        law,stock=laws[form]
        for mi,model in enumerate(MODEL_NAMES):
            cohorts=[]
            for draw in range(DRAWS):
                selected=None if mi==0 else choices[(mi-1)//2][draw]
                rate=None if mi==0 else params[5*(mi-1)+selected]
                rng=Random(seed+1000000*(mi+1)+100000*fi+draw)
                pool=[] if not audit else deque(maxlen=512)
                output=[]
                for record in records:
                    n=len(" ".join(pair[fi] for pair in record["words"]))
                    current=[] if mi==0 else list(pool)
                    text=span.draw_line(n,current,law,rate["onset"] if rate else .125,
                        rate["persistence"] if rate else .5,model.endswith("BOUNDED"),rng,audit)
                    assert len(text)==n
                    output.append(text)
                    if audit:
                        pool.extend((c,j+1<len(text)) for j,c in enumerate(text))
                    else:
                        pool=span.extend_pool(pool,text)
                    budget()
                cohorts.append(dict(component=selected,sha256=digest(output),moments=moments(output,stock)))
            result[form][model]=cohorts
    return dict(seed=seed,component_choices=choices,forms=result)

def group_record(records,laws,params,alphabet,seed,audit,budget):
    weights=[np.full((4,5),-log2(5)) for _ in FORMS]
    sums={panel:np.zeros((2,5)) for panel in PANELS}
    count=Counter()
    pools=[[],[]]
    proof=[[],[]]
    symbols=[0,0]
    texts=[[],[]]
    membership=Counter()
    onset=np.array([p["onset"] for p in params])
    persistence=np.array([p["persistence"] for p in params])
    bounded=np.array([False]*5+[True]*5+[False]*5+[True]*5)
    for record in records:
        predictions=[]
        for fi,form in enumerate(FORMS):
            text=" ".join(pair[fi] for pair in record["words"])
            texts[fi].append(text)
            law,_=laws[form]
            q=law.path(text)
            bits=(span.audited_batch(text,q,pools[fi],alphabet,onset,persistence,bounded)
                if audit else span.batched_filter(text,q,pools[fi],alphabet,onset,persistence,bounded))
            words=[]
            cursor=0
            for pair in record["words"]:
                word=pair[fi]
                stop=cursor+len(word)+(cursor+len(word)<len(text))
                values=[fsum(np.log2(q[cursor:stop]))]
                for mi in range(4):
                    before=mixing.log_sum(weights[fi][mi],audit)
                    weights[fi][mi]+=bits[mi*5:(mi+1)*5,cursor:stop].sum(axis=1)
                    values.append(mixing.log_sum(weights[fi][mi],audit)-before)
                words.append(values)
                cursor=stop
            assert cursor==len(text)
            predictions.append(words)
            proof[fi].append([record["run"],len(pools[fi]),digest(pools[fi])])
            pools[fi]=span.extend_pool(pools[fi],text)
            symbols[fi]+=len(text)
        for pair,first,second in zip(record["words"],*predictions,strict=True):
            status=("F" if pair[0] in laws["facs"][1] else "U")+("F" if pair[1] in laws["dipl"][1] else "U")
            membership[status]+=1
            panels=["ALL_WORDS"]
            if status=="UU":
                panels.append("UU")
                if len(pair[0])==len(pair[1]):
                    panels.append("UU_SAME_WIDTH")
            if status=="FF":
                panels.append("FF")
            if pair[0]!=pair[1]:
                panels.append("CHANGED")
            for panel in panels:
                sums[panel]+=np.array((first,second))
                count[panel]+=1
        budget()
    components=[(weight+log2(5)).tolist() for weight in weights]
    for fi in range(2):
        for mi in range(4):
            value=mixing.log_sum(components[fi][mi],audit)-log2(5)
            assert abs(value-sums["ALL_WORDS"][fi,mi+1])<1e-9
    actual=[moments(texts[fi],laws[form][1]) for fi,form in enumerate(FORMS)]
    return dict(runs=len(records),words=count["ALL_WORDS"],symbols=symbols,membership=dict(membership),
        panels={p:dict(n=count[p],sums=sums[p].tolist()) for p in PANELS},
        component_full_bits=components,roster_sha256=digest(records),causal_pool_sha256=[digest(p) for p in proof],
        observed=actual,generation=generation(records,laws,params,seed,audit,budget))


def estimate(values,seed,audit,margin):
    return previous.joint.memory.infer(values,seed,audit,margin)


def assess(book,panel,audit):
    minimum,events=(300,25) if panel in ("UU","CHANGED") else (150,15)
    if panel=="ALL_WORDS":
        minimum,events=1000,50
    n=sum(row["panels"][panel]["n"] for row in book.values())
    nonzero=sum(row["panels"][panel]["n"]>0 for row in book.values())
    ready=n>=minimum and nonzero>=events
    arms={form:{} for form in FORMS}
    changes={}
    for ci,(name,a,b) in enumerate(CONTRASTS):
        values=[]
        for fi,form in enumerate(FORMS):
            rates={p:(row["panels"][panel]["sums"][fi][a]-row["panels"][panel]["sums"][fi][b])/row["panels"][panel]["n"]
                   if row["panels"][panel]["n"] else 0. for p,row in sorted(book.items())}
            values.append(rates)
            arms[form][name]=estimate(rates,2198000+100*PANELS.index(panel)+ci%3,audit,.02) if ready else dict(status="UNASSESSABLE")
        paired={p:values[1][p]-values[0][p] for p in values[0]}
        changes[name]=estimate(paired,2198000+100*PANELS.index(panel)+ci%3,audit,.02) if ready else dict(status="UNASSESSABLE")
    return dict(support=dict(words=n,events=nonzero,total_events=len(book),zero_events=len(book)-nonzero,passes=ready),
                arms=arms,changes=changes)


def full_assessment(book,audit):
    ready=sum(r["runs"] for r in book.values())>=1000 and len(book)>=50
    result={}
    for fi,form in enumerate(FORMS):
        tests={}
        for ci,(name,a,b) in enumerate(CONTRASTS):
            rates={p:(row["panels"]["ALL_WORDS"]["sums"][fi][a]-row["panels"]["ALL_WORDS"]["sums"][fi][b])/row["symbols"][fi]
                   for p,row in sorted(book.items())}
            tests[name]=estimate(rates,2198800+ci%3,audit,.005) if ready else dict(status="UNASSESSABLE")
        result[form]=dict(support=ready,tests=tests)
    return result


def generation_summary(book):
    result={}
    for fi,form in enumerate(FORMS):
        actual=np.mean([previous.moment_rates(row["observed"][fi][:7]) for _,row in sorted(book.items())],axis=0)
        models={}
        for model in MODEL_NAMES:
            draws=np.array([np.mean([previous.moment_rates(row["generation"]["forms"][form][model][k]["moments"][:7])
                for _,row in sorted(book.items())],axis=0) for k in range(DRAWS)])
            tests={}
            for j,(name,margin) in enumerate(zip(previous.METRICS,previous.TOLERANCES,strict=True)):
                lo,hi,mean=float(draws[:,j].min()),float(draws[:,j].max()),float(draws[:,j].mean())
                tests[name]=dict(actual=float(actual[j]),mean=mean,range=[lo,hi],margin=margin,
                    passes=bool(lo<=actual[j]<=hi and abs(mean-actual[j])<=margin))
            models[model]=dict(joint=all(t["passes"] for t in tests.values()),tests=tests,
                zero_word_events=[sum(row["generation"]["forms"][form][model][k]["moments"][1]==0 for row in book.values()) for k in range(DRAWS)],
                zero_pair_events=[sum(row["generation"]["forms"][form][model][k]["moments"][3]==0 for row in book.values()) for k in range(DRAWS)],
                observed_leading_mark_words=sum(row["observed"][fi][7] for row in book.values()),
                generated_leading_mark_words=[sum(row["generation"]["forms"][form][model][k]["moments"][7] for row in book.values()) for k in range(DRAWS)])
        result[form]=models
    return result


def verdict(panels,full):
    if not panels["UU"]["support"]["passes"] or not all(row["support"] for row in full.values()):
        return "UNASSESSABLE_PAIRED_UNFAMILIAR"
    statuses=[panels["UU"]["changes"][name]["status"] for name in ("ZL_SPAN_FRESH","IT_SPAN_FRESH")]
    if statuses==["POSITIVE","POSITIVE"]:
        return "EXPANSION_INCREASES_UNFAMILIAR_SPAN_GAIN"
    if statuses==["NEGATIVE","NEGATIVE"]:
        return "EXPANSION_DECREASES_UNFAMILIAR_SPAN_GAIN"
    if statuses==["EQUIVALENT","EQUIVALENT"]:
        return "EXPANSION_EFFECT_WITHIN_MARGIN"
    return "OPEN_OR_MIXED"


def evaluate(alignment,runs,audit,budget,checkpoint,owned):
    frames,alphabet,source_info=project(alignment,runs,audit,budget,owned)
    assert len(frames)>=5
    params,labels=parameters()
    laws,fit_info,tables=fit(frames,alphabet,audit,budget,checkpoint)
    book={}
    for pi,(p,records) in enumerate(frames.items()):
        fold=records[0]["fold"]
        assert all(r["fold"]==fold for r in records)
        assert p in fit_info[str(fold)]["held"] and p not in fit_info[str(fold)]["train"]
        book[p]=group_record(records,laws[fold],params,alphabet,219800000000+pi*1000000000,audit,budget)
        checkpoint(dict(stage="HISTORICAL_EVENT_COMPLETE",event=p,runs=len(records),words=book[p]["words"]))
    panels={p:assess(book,p,audit) for p in PANELS}
    full=full_assessment(book,audit)
    result=dict(outcome=verdict(panels,full),source_info=source_info,frames=frames,alphabet=list(alphabet),
        rate_parameters=params,rate_labels=labels,parameter_witness_sha256=base.sha(GATE),
        fits=fit_info,ledger=book,panels=panels,full=full,generation=generation_summary(book),protected_access=False)
    return result,tables


def run_once(sources,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    working_set=memory_probe()
    base.write(out+"/"+phase+"_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,working_set())
        if peak>=768*1024**2 or time.monotonic()-start>=HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")
    try:
        with (ROOT/out/(phase+"_source_journal.jsonl")).open("xb") as journal, (ROOT/out/(phase+"_progress.jsonl")).open("xb") as progress:
            def mark(path,expected):
                assert path not in consumed
                journal.write(encode(dict(path=path,sha256=expected,role="OWNED_INVENTED" if owned else "DERIVED_E013_PAIRED_RUNS")))
                journal.flush()
                consumed.append(path)
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
                budget()
            inputs=[source_stream(p,h,consumed,mark) for p,h in sources.items()]
            assert len(inputs)==2
            result,tables=evaluate(*inputs,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<16*1024**2 and len(encode(tables))<8*1024**2
        base.write(out+"/"+phase+"_model_tables.json.gz",tables,True)
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(out+"/"+phase+"_original_failure.json",dict(freeze=freeze,error_type=type(error).__name__,error=str(error),
            consumed=consumed,remaining_passes_retired=True,seconds=time.monotonic()-start,peak_working_set_bytes=peak))
        raise


def fixture(out):
    alignment=out+"/invented_alignment.jsonl.gz"
    runs=out+"/invented_runs.jsonl.gz"
    lengths=[1]*1727+[2]*1635+[7]*6251+[6]*1734
    assert len(lengths)==11347 and sum(lengths)==59158
    alphabet=[chr(0x100+i) for i in range(145)]+list("abcdefABCDEF")+["\u0301","\u0304","\ue000"]
    rng=Random(2198)
    treated=set(rng.sample(range(59158),21275))
    serial=accepted=excluded=0
    with gzip.open(ROOT/alignment,"xb") as af, gzip.open(ROOT/runs,"xb") as rf:
        for run_index,size in enumerate(lengths):
            page_id="owned_page_"+str(run_index*123//len(lengths))
            line=page_id+"_line_"+str(run_index)
            if excluded<4068:
                row=dict(record_id="excluded"+str(excluded),byte_start=serial,
                    page_event_path=page_id,line_event_path=line,status="excluded",reason="OWNED_EXCLUSION")
                af.write(encode(row))
                serial+=1
                excluded+=1
            ids=[]
            for _ in range(size):
                identity="owned_word_"+str(accepted)
                ids.append(identity)
                j=accepted%len(alphabet)
                k=(accepted//len(alphabet))%len(alphabet)
                l=(accepted//len(alphabet)**2)%len(alphabet)
                word="aa"+alphabet[j]+"bb"+alphabet[k]+"cc"+alphabet[l]
                if accepted not in treated:
                    if accepted%7==0:
                        word="aabbcc"
                    if accepted%19==0:
                        word="aab bcc"
                    if accepted%29==0:
                        word="\u0301aabbcc"
                    facs=dipl=word
                    chunks,spans=[word],[]
                    kind="unchanged"
                else:
                    if accepted%11==0:
                        prefix,suffix="aa","bbcc"
                        before="X"
                        after=alphabet[j]+alphabet[k]+alphabet[l]
                    elif accepted%13==0:
                        prefix,suffix="aa","cc"
                        before=alphabet[j]+alphabet[k]+alphabet[l]
                        after="zz"
                    else:
                        prefix,suffix=word[:2],word[3:]
                        before=word[2]
                        after=before+(" ab" if accepted%17==0 else "\u0301")
                    if before==after:
                        after+="\u0301"
                    chunks=[prefix,suffix]
                    spans=[dict(facs=dict(text=before),dipl=dict(text=after))]
                    facs,dipl=prefix+before+suffix,prefix+after+suffix
                    kind="marked_changed"
                af.write(encode(dict(record_id=identity,byte_start=serial,page_event_path=page_id,
                    line_event_path=line,status="accepted",reason=None,source_flags=[],
                    facs=facs,dipl=dipl,outside_chunks=chunks,spans=spans,**{"class":kind})))
                serial+=1
                accepted+=1
            rf.write(encode(dict(run_id="run"+str(run_index),page_event_path=page_id,line_event_path=line,record_ids=ids)))
    assert accepted==59158 and excluded==4068
    return {alignment:base.sha(alignment),runs:base.sha(runs)}


def qualify():
    check=base.load(OUT+"/preparation/kernel_qualification_v3.json")
    assert check["status"]=="PASS" and check["independent_scalar_batch_cases"]==4800
    for word in ("a b","A\u0301bc","ābc"):
        encoded=encode_word(word)
        assert encoded.replace("\x00"," ")==word and len(encoded)==len(word)
    for statuses,expected in ((["POSITIVE"]*2,"EXPANSION_INCREASES_UNFAMILIAR_SPAN_GAIN"),
        (["NEGATIVE"]*2,"EXPANSION_DECREASES_UNFAMILIAR_SPAN_GAIN"),
        (["EQUIVALENT"]*2,"EXPANSION_EFFECT_WITHIN_MARGIN"),(["OPEN","POSITIVE"],"OPEN_OR_MIXED")):
        panels={"UU":dict(support=dict(passes=True),changes={name:dict(status=status) for name,status in zip(("ZL_SPAN_FRESH","IT_SPAN_FRESH"),statuses,strict=True)})}
        assert verdict(panels,{form:dict(support=True) for form in FORMS})==expected
    assert verdict({"UU":dict(support=dict(passes=False))},{form:dict(support=True) for form in FORMS})=="UNASSESSABLE_PAIRED_UNFAMILIAR"


def verify_producer(out,freeze,paths):
    receipt=base.load(out+"/producer_complete.json")
    assert receipt["status"]=="COMPLETE" and receipt["freeze_commit"]==freeze and receipt["sources_consumed"]==paths
    filename=out+"/producer.json.gz"
    assert receipt["outputs"]=={filename:base.sha(filename)}
    assert not (ROOT/out/"producer_original_failure.json").exists()


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        qualify()
        sources=fixture(out)
        run_once(sources,out,False,"0"*40,True)
        verify_producer(out,"0"*40,list(sources))
        receipt=run_once(sources,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result["panels"]["UU"]["support"]["passes"]
        assert all(f["support"] for f in result["full"].values())
        assert result["source_info"]["counts"]["runs"]==7985 and result["source_info"]["counts"]["words"]==46176
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),
            source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact full-size paired source and conservative run schema",
        "nonempty original tails and reversible inside-word spaces with case and marks",
        "distinct fixed native-witness rate panels, page-excluded three-fold fits",
        "complete proper mixture and source-generated-history checks with retained malformed output",
        "supported common-UU matched endpoints and all integer summaries"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["sources"]==SOURCES and not set(SOURCES)&set(reg["bindings"])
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
    if audit:
        verify_producer(OUT,freeze,list(SOURCES))
    print(json.dumps(run_once(SOURCES,OUT,audit,freeze)))


if __name__=="__main__":
    main()
