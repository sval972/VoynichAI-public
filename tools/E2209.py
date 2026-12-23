"""Calibrate the enlarged edit-support ceiling in paired readable writing."""
from hashlib import sha256
from math import fsum
from pathlib import Path
import json,shutil,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2198 as historical,E2202 as native,E1580 as finalizer
from src.statistics import readable_edit_ceiling as model
from src.statistics.page_edit_support import WordSupportIndex
base,page,encode=historical.base,historical.page,historical.encode
SOURCE={"results/E2198/producer.json.gz":"b67330c499a22fc725f2d74acf6d55a1ed6875b98236473422a4eb36d60ad0ed"}
OWNED_SOURCE="results/E2198/owned/1795047880450637400/producer.json.gz"
OWNED_SHA="dfc409c42531d3477f85bb9017c5e618342d124611fd8e66db4118ba1adf68ae"
OUT="results/E2209"
REG="data/metadata/E2209_registration.json"
CODE="tools/E2209.py"
PROTOCOL="experiments/E2209_READABLE_EDIT_CEILING_PROTOCOL.md"
HARD_SECONDS=900
MAIN_BYTES=16*1024**2
CELLS=("facs_ZL","facs_IT","dipl_ZL","dipl_IT")

def digest(value):
    return sha256(encode(value)).hexdigest()

def assess(book,audit):
    cells={p:r for p,r in book.items() if r["n"]}
    n=sum(r["n"] for r in cells.values())
    support=dict(n=n,events=len(cells),total_events=len(book),zero_events=len(book)-len(cells),
        passes=n>=300 and len(cells)>=25)
    tests={}
    for j,name in enumerate(CELLS):
        values={p:r["sums"][j]/r["n"] for p,r in cells.items()}
        tests[name]=historical.estimate(values,2209000,audit,.02) if support["passes"] else dict(status="UNASSESSABLE")
    return dict(support=support,tests=tests,seed=2209000)

def verdict(assessment):
    if not assessment["support"]["passes"]:return "UNASSESSABLE_READABLE_EDIT_CEILING"
    statuses=[assessment["tests"][name]["status"] for name in CELLS]
    if statuses==["POSITIVE"]*4:return "READABLE_EDIT_CEILING_CUE"
    if statuses==["NEGATIVE"]*4:return "READABLE_EDIT_CEILING_NEGATIVE"
    if statuses==["EQUIVALENT"]*4:return "READABLE_EDIT_CEILING_WITHIN_MARGIN"
    return "OPEN_OR_MIXED"


# Pure original frame/parameter guards, without importing the parked pipeline.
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


def evaluate(archive,audit,budget,checkpoint,owned):
    frames,alphabet=projected(archive,owned)
    params=parameters(archive)
    source=dict(frames=frames,source_info=archive["source_info"])
    assert len(encode(source))<=7*1024**2
    laws,info,tables=historical.fit(frames,alphabet,audit,budget,checkpoint)
    assert info==archive["fits"]
    book={}
    for fold in range(5):
        indexes=[None,None] if audit else [WordSupportIndex(laws[fold][form][1]) for form in model.FORMS]
        budget()
        for p,records in sorted(frames.items()):
            if records[0]["fold"]!=fold:
                continue
            assert p in info[str(fold)]["held"] and p not in info[str(fold)]["train"]
            result=model.page_scores(records,laws[fold],params,indexes,audit,budget)
            proof=result.pop("support_proof")
            result["support_sha256"]=digest(proof)
            assert all(len(encode(row))<=160 for row in result["primary"])
            book[p]=result
            checkpoint(dict(stage="READABLE_EDIT_CEILING_EVENT_COMPLETE",event=p,runs=len(records),primary=result["n"]))
        indexes=None
        budget()
    book=dict(sorted(book.items()))
    assessment=assess(book,audit)
    result=dict(outcome=verdict(assessment),**source,alphabet=list(alphabet),fits=info,ledger=book,
        assessment=assessment,cells=CELLS,rate_parameters=params,
        parameter_witness_sha256=base.sha(historical.GATE),protected_access=False,
        source_role="DERIVED_E2198_HISTORICAL_PAIRED_FRAMES",first_source_words_omitted=True,
        first_characters_and_N_supplied=True,whole_prior_scores_and_generation_decoded_unused=True,
        original_case_Unicode_marks_internal_space_encoding_preserved=True,
        E2203_pipeline_and_old_endpoints_not_executed=True,original_source_admissions=0)
    metadata={k:v for k,v in result.items() if k not in ("frames","source_info","ledger")}
    metadata["ledger"]={p:{**r,"primary":[]} for p,r in book.items()}
    assert len(encode(metadata))<=1024**2
    assert len(encode(result))<MAIN_BYTES
    return result,tables

def run_once(path,expected,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    assert MAIN_BYTES==finalizer.MAX_OUTPUT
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
                role="OWNED_INVENTED_HISTORICAL" if owned else "DERIVED_E2198_HISTORICAL_PAIRED_FRAMES"))
            consumed.append(path)
            result,tables=evaluate(native.reference.read_archive(path,expected),audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<MAIN_BYTES and len(encode(tables))<4*1024**2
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
        assert base.load(OUT+"/preparation/qualification.json")["status"]=="PASS"
        assert MAIN_BYTES==finalizer.MAX_OUTPUT and base.sha(OWNED_SOURCE)==OWNED_SHA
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
    if sys.argv[1:]==["--owned"]:owned();return
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not set(SOURCE)&set(reg["bindings"])
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS" and MAIN_BYTES==finalizer.MAX_OUTPUT
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,CODE,PROTOCOL):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:print("PREFLIGHT_PASS");return
    audit="--audit" in sys.argv;phase="auditor" if audit else "producer"
    assert not (ROOT/OUT/(phase+"_started.json")).exists()
    path,expected=next(iter(SOURCE.items()))
    if audit:native.core.joint.verify_producer_receipt(OUT,freeze,path)
    print(json.dumps(run_once(path,expected,OUT,audit,freeze)))

if __name__=="__main__":main()
