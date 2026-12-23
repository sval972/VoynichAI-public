"""Support-envelope assay for a whole-page one-edit donor class."""
from collections import Counter,defaultdict
from hashlib import sha256
from math import fsum,log2
from pathlib import Path
import json,shutil,subprocess,sys,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2202 as previous
from src.statistics import page_edit_support as edits
reference,core=previous.reference,previous.core
base,page,encode=previous.base,previous.page,previous.encode
SOURCE={"results/E2202/producer.json.gz":"15b57a4a26e3ee1c2aa2b3e1b69f09f08b2a8e501c82c125a7afbd490ddd9c0d"}
OWNED_SOURCE="results/E2202/owned/1795062285729470600/producer.json.gz"
OWNED_SHA="cb71e89569da60d949395adf4b576bf0b423560abba736041bc3d74fa700e93d"
OUT="results/E2207"
REG="data/metadata/E2207_registration.json"
CODE="tools/E2207.py"
PROTOCOL="experiments/E2207_PAGE_EDIT_CEILING_PROTOCOL.md"
VIEWS=previous.VIEWS
HARD_SECONDS=300
COLUMNS=("page","locus","source_word_index","word","unfamiliar","final","donor","ROW_remainder","LOCAL_remainder")

def digest(value):
    return sha256(encode(value)).hexdigest()

def assess(book,vi,audit):
    cells={g:r["primary"] for g,r in book.items() if r["primary"]["n"]}
    n=sum(r["n"] for r in cells.values())
    support=dict(n=n,groups=len(cells),passes=n>=150 and len(cells)>=20)
    values={g:r["gain"]/r["n"] for g,r in cells.items()}
    test=core.joint.memory.infer(values,2207000+1000*vi,audit,.02) if support["passes"] else dict(status="UNASSESSABLE")
    return dict(support=support,test=test,seed=2207000+1000*vi)

def verdict(views):
    panels=[v["assessment"] for v in views.values()]
    if not all(p["support"]["passes"] for p in panels):return "UNASSESSABLE_PAGE_EDIT_CEILING"
    states=[p["test"]["status"] for p in panels]
    if states==["POSITIVE"]*2:return "PAGE_EDIT_UNAVAILABLE_INCREMENT"
    if states==["NEGATIVE"]*2:return "PAGE_EDIT_UNAVAILABLE_NEGATIVE"
    if states==["EQUIVALENT"]*2:return "PAGE_EDIT_INCREMENT_WITHIN_MARGIN"
    return "OPEN_OR_MIXED"

def group_record(members,archived,law,stock,params,audit,budget):
    pages=defaultdict(list)
    for row in members:pages[row["page"]].append(row)
    old={(r["page"],r["locus"],r["source_word_index"]):r for r in archived["word_ledger"]}
    ledger=[];maximum=0.;categories=defaultdict(lambda:dict(n=0,gain=0.))
    primary_n=0;primary_terms=[]
    for p,rows in sorted(pages.items()):
        allwords=[w for r in rows for w in r["text"].split(" ")]
        support=(edits.audited_support if audit else edits.indexed_support)(allwords)
        learned=reference.models.AdaptiveRows(law,audit)
        pool=[]
        for row in rows:
            text=row["text"]
            q=learned.path(text)
            raw=np.log2(q)
            local=(previous.local.filter_counts(text,q,pool,params["onset"],params["persistence"]) if audit else
                previous.local.filter_local(text,q,pool,params["onset"],params["persistence"],False))
            words=text.split(" ");offset=0
            for wi,word in enumerate(words):
                final=wi+1==len(words);stop=offset+len(word)+(not final)
                ident=p,row["locus"],row["source_word_indices"][wi]
                saved=old.pop(ident)
                assert saved["word"]==word and saved["offset"]==offset and saved["stop"]==stop
                assert saved["unfamiliar"]==(word not in stock) and saved["final"]==final
                computed=[]
                for j,inc in ((1,raw),(2,local)):
                    block=fsum(inc[offset:stop]);first=float(inc[offset]);remainder=fsum(inc[offset+1:stop])
                    maximum=max(maximum,abs(saved["block"][j]-block),abs(saved["first"][j]-first),
                        abs(saved["remainder"][j]-remainder))
                    computed.append(remainder)
                assert maximum<1e-9
                gain=computed[1]-computed[0]
                donor=support[word];unfamiliar=word not in stock
                category=("FINAL" if final else "COVERED" if donor is not None else "UNCOVERED")+("_UNFAMILIAR" if unfamiliar else "_FAMILIAR")
                categories[category]["n"]+=1;categories[category]["gain"]+=gain
                if not final and unfamiliar and donor is None:
                    primary_n+=1;primary_terms.append(gain)
                ledger.append([*ident,word,unfamiliar,final,donor,*computed])
                offset=stop
            assert offset==len(text)
            pool=reference.models.spans.extend_pool(pool,text)
            budget()
    assert not old and sum(r["n"] for r in categories.values())==len(ledger)
    return dict(words=len(ledger),primary=dict(n=primary_n,gain=fsum(primary_terms)),
        categories=dict(sorted(categories.items())),word_rows=ledger,maximum_archived_increment_error=maximum)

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
        for g,members in sorted(groups.items()):
            fold=members[0]["fold"]
            assert g in info[str(fold)]["held"] and g not in info[str(fold)]["train"]
            book[g]=group_record(members,archive["views"][view]["ledger"][g],*laws[fold],audit,budget)
            checkpoint(dict(stage="PAGE_EDIT_SUPPORT_GROUP_COMPLETE",view=view,group=g,primary=book[g]["primary"]["n"]))
        views[view]=dict(frames=records,fits=info,ledger=book,assessment=assess(book,vi,audit))
    return dict(outcome=verdict(views),views=views,word_columns=COLUMNS,
        source_policy_counts=archive["source_policy_counts"],protected_access=False,source_role="DERIVED_E2202_ALL_TRAIN_FRAMES",
        prior_word_scores_declared_input_and_recomputed=True,whole_old_generation_decoded_unused=True,
        donor_bank="All other complete retained page-word occurrences including future",
        typed_codepoints_only=True,original_first_MS_words_omitted=True,
        first_characters_and_N_supplied=True,parameter_witness_sha256=base.sha(reference.GATE)),tables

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
                role="OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2202_ALL_TRAIN_FRAMES"))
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
