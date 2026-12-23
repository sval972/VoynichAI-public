"""Enlarge the frozen one-edit donor bank with the predictor's fitting stock."""
from collections import Counter,defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
import json,shutil,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2207 as previous
reference,core=previous.reference,previous.core
base,page,encode,edits=previous.base,previous.page,previous.encode,previous.edits
SOURCE={"results/E2207/producer.json.gz":"1f8e6ba3c539f2da04721f81eb5de005e8a6ae77dedeeb7d35199df916eba1dd"}
OWNED_SOURCE="results/E2207/owned/1795079065930409900/producer.json.gz"
OWNED_SHA="0a97e8d7a2a7f0309ecb5205616aac1cb275fbe743cdb1b79bb51de2b1a63442"
OUT="results/E2208"
REG="data/metadata/E2208_registration.json"
CODE="tools/E2208.py"
PROTOCOL="experiments/E2208_FITTING_STOCK_EDIT_PROTOCOL.md"
VIEWS=previous.VIEWS
HARD_SECONDS=300
COLUMNS=previous.COLUMNS

def digest(value):
    return sha256(encode(value)).hexdigest()

def target_support(words,targets,audit):
    if not audit:
        all_support=edits.indexed_support(words)
        return {w:all_support[w] for w in sorted(set(targets))}
    frequency=Counter(words)
    candidates=sorted(frequency)
    return {w:next((v for v in candidates if (v!=w or frequency[w]>1) and
        abs(len(w)-len(v))<=1 and edits.edit_distance(w,v)<=1),None) for w in sorted(set(targets))}

def extend_group(members,archived,stock,audit,budget):
    pages=defaultdict(list)
    for row in members:pages[row["page"]].append(row)
    supported={}
    for p,rows in sorted(pages.items()):
        words=[w for row in rows for w in row["text"].split(" ")]
        supported[p]=target_support(words+sorted(stock),words,audit)
        budget()
    extended=[];gains=[];counts=Counter()
    lookup={(r["page"],r["locus"],i):(word,wi+1==len(r["source_word_indices"]))
        for r in members for wi,(i,word) in enumerate(zip(r["source_word_indices"],r["text"].split(" "),strict=True))}
    for entry in archived["word_rows"]:
        p,locus,index,word,unfamiliar,final,old_donor,row_score,local_score=entry
        assert lookup.pop((p,locus,index))==(word,final)
        assert unfamiliar==(word not in stock)
        donor=supported[p][word]
        assert old_donor is None or donor is not None
        if donor is None:
            assert word not in stock
        if not final and unfamiliar:
            state="PREVIOUSLY_COVERED" if old_donor is not None else "NEWLY_COVERED" if donor is not None else "STILL_UNCOVERED"
            counts[state]+=1
        if not final and unfamiliar and donor is None:gains.append(local_score-row_score)
        extended.append(donor)
    assert not lookup and len(extended)==archived["words"]
    assert counts["NEWLY_COVERED"]+counts["STILL_UNCOVERED"]==archived["primary"]["n"]
    result=dict(archived)
    result.update(extended_donors=extended,extended_primary=dict(n=len(gains),gain=fsum(gains)),
        support_transitions=dict(sorted(counts.items())))
    return result

def assess(book,vi,audit):
    cells={g:r["extended_primary"] for g,r in book.items() if r["extended_primary"]["n"]}
    n=sum(r["n"] for r in cells.values())
    support=dict(n=n,groups=len(cells),passes=n>=150 and len(cells)>=20)
    values={g:r["gain"]/r["n"] for g,r in cells.items()}
    test=core.joint.memory.infer(values,2208000+1000*vi,audit,.02) if support["passes"] else dict(status="UNASSESSABLE")
    return dict(support=support,test=test,seed=2208000+1000*vi)

def verdict(views):
    panels=[v["assessment"] for v in views.values()]
    if not all(p["support"]["passes"] for p in panels):return "UNASSESSABLE_FITTING_STOCK_EDIT"
    states=[p["test"]["status"] for p in panels]
    if states==["POSITIVE"]*2:return "FITTING_STOCK_EDIT_UNAVAILABLE_INCREMENT"
    if states==["NEGATIVE"]*2:return "FITTING_STOCK_EDIT_UNAVAILABLE_NEGATIVE"
    if states==["EQUIVALENT"]*2:return "FITTING_STOCK_EDIT_WITHIN_MARGIN"
    return "OPEN_OR_MIXED"

def evaluate(archive,split,folds,audit,budget,checkpoint,owned):
    frames=reference.projected(archive,split,folds,owned)
    assert tuple(archive["word_columns"])==COLUMNS
    assert archive["source_role"]=="DERIVED_E2202_ALL_TRAIN_FRAMES"
    views,tables={},{}
    for vi,view in enumerate(VIEWS):
        records=frames[view]
        laws,info,tables[view]=reference.spatial.fitted(records,view,audit,budget)
        assert info==archive["views"][view]["fits"]
        groups=defaultdict(list)
        for row in records:groups[row["group"]].append(row)
        book={}
        for g,members in sorted(groups.items()):
            fold=members[0]["fold"]
            assert g in info[str(fold)]["held"] and g not in info[str(fold)]["train"]
            book[g]=extend_group(members,archive["views"][view]["ledger"][g],laws[fold][1],audit,budget)
            checkpoint(dict(stage="FITTING_STOCK_EDIT_GROUP_COMPLETE",view=view,group=g,primary=book[g]["extended_primary"]["n"]))
        reproduced=previous.assess(book,vi,audit)
        maximum=previous.previous.compare(reproduced,archive["views"][view]["assessment"])
        assert maximum<1e-9
        views[view]=dict(frames=records,fits=info,ledger=book,assessment=assess(book,vi,audit),
            page_reference=archive["views"][view]["assessment"],page_reference_maximum_error=maximum)
    return dict(outcome=verdict(views),views=views,word_columns=COLUMNS,
        source_policy_counts=archive["source_policy_counts"],protected_access=False,source_role="DERIVED_E2207_ALL_TRAIN_FRAMES",
        original_forecast_numbers_preserved=True,fitting_stock_rebuilt=True,
        requires_independent_forecast_integrity_verification=True,
        donor_bank="All other retained page occurrences plus all off-three-fold fitting word types",
        typed_codepoints_only=True,original_first_MS_words_omitted=True,first_characters_and_N_supplied=True,
        parameter_witness_sha256=base.sha(reference.GATE)),tables


def run_once(path,expected,split,folds,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(out+"/"+phase+"_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        if peak>=768*1024**2 or time.monotonic()-start>=HARD_SECONDS:raise RuntimeError("time or memory cap exceeded")
    try:
        with (ROOT/out/(phase+"_progress.jsonl")).open("xb") as stream:
            def checkpoint(row):
                stream.write(encode(row));stream.flush()
                assert stream.tell()<1024**2
                budget()
            base.write(out+"/"+phase+"_source_journal.json",dict(path=path,sha256=expected,
                role="OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2207_ALL_TRAIN_FRAMES"))
            consumed.append(path)
            result,tables=evaluate(reference.read_archive(path,expected),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<8*1024**2 and len(encode(tables))<4*1024**2
        base.write(out+"/"+phase+"_model_tables.json.gz",tables,True)
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(out+"/"+phase+"_original_failure.json",dict(freeze=freeze,error_type=type(error).__name__,error=str(error),
            consumed=consumed,remaining_passes_retired=True,seconds=time.monotonic()-start,peak_working_set_bytes=peak))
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
        base.write(out+"/invented_layout.json",layout)
        run_once(path,OWNED_SHA,layout["split"],layout["folds"],out,False,"0"*40,True)
        core.joint.verify_producer_receipt(out,"0"*40,path)
        receipt=run_once(path,OWNED_SHA,layout["split"],layout["folds"],out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),
            source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,complete=receipt))
    print(out+"/qualification.json")

def main():
    if sys.argv[1:]==["--owned"]:owned();return
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not set(SOURCE)&set(reg["bindings"])
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,CODE,PROTOCOL):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:print("PREFLIGHT_PASS");return
    audit="--audit" in sys.argv;phase="auditor" if audit else "producer"
    assert not (ROOT/OUT/(phase+"_started.json")).exists()
    path,expected=next(iter(SOURCE.items()))
    if audit:core.joint.verify_producer_receipt(OUT,freeze,path)
    split,folds=reference.markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(path,expected,split,folds,OUT,audit,freeze)))

if __name__=="__main__":main()
