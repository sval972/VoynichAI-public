"""Test fixed forecasts outside all-segmentation documented-unit edit support."""
from collections import Counter,defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
import json,shutil,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2208 as previous
from tools.E2202 import compare
from tools.prepare_unit_edit_reference import validate as validate_palette
from src.statistics import unit_edit_support as units_model
reference,core=previous.reference,previous.core
base,page,encode=previous.base,previous.page,previous.encode
SOURCE={"results/E2208/producer.json.gz":"7c23f6e17065796d8cf7b707622aa68849431ae225d8d0b26baabebc697c0da5"}
OWNED_SOURCE="results/E2208/owned/1795080137833650100/producer.json.gz"
OWNED_SHA="595c4c097440092a7baa45bd875eed6dadbb5f0cb0635f30696e246788243220"
PALETTE="results/preparation/20261119_unit_edit_reference/frozen_palette.json"
PALETTE_SHA="c0f81674bc1a4d569723243573a1837edb605ea744a2eeae0f113d68ec1db2dd"
OUT="results/E2210"
REG="data/metadata/E2210_registration.json"
CODE="tools/E2210.py"
PROTOCOL="experiments/E2210_UNIT_EDIT_CEILING_PROTOCOL.md"
VIEWS=previous.VIEWS
HARD_SECONDS=300
COLUMNS=previous.COLUMNS

def digest(value):
    return sha256(encode(value)).hexdigest()

def parameters():
    assert base.sha(PALETTE)==PALETTE_SHA
    packet=base.load(PALETTE)
    assert packet["source_sha256"]=="bb91fd7b68e1042eda554b7802ffbda08fd7bea5cab95c06729bee2e1455a746"
    assert packet["all_segmentations_allowed"] is True and packet["external_manuscript_informed_rule_palette"] is True
    assert packet["role"]=="REFERENCE_RULE_DEFINITIONS_NOT_CORPUS"
    assert validate_palette(packet["source_inventory"])==packet["palettes"]
    return {view:tuple(packet["palettes"][view.split("_")[0]]) for view in VIEWS}

def extend_group(members,archived,stock,palette,fit_index,audit,budget):
    pages=defaultdict(list)
    for row in members:pages[row["page"]].append(row)
    supported={}
    for p,rows in sorted(pages.items()):
        words=[w for row in rows for w in row["text"].split(" ")]
        if audit:
            supported[p]=units_model.direct_donors(words+sorted(stock),words,palette,True)
        else:
            page_index=units_model.UnitEditIndex(words,palette)
            found={}
            for word in sorted(set(words)):
                choices=(page_index.donor(word,True),fit_index.donor(word))
                available=[v for v in choices if v is not None]
                found[word]=min(available) if available else None
            supported[p]=found
        budget()
    donors=[];gains=[];counts=Counter()
    lookup={(row["page"],row["locus"],i):(word,wi+1==len(row["source_word_indices"]))
        for row in members for wi,(i,word) in enumerate(zip(row["source_word_indices"],row["text"].split(" "),strict=True))}
    assert len(archived["extended_donors"])==len(archived["word_rows"])
    for entry,old_donor in zip(archived["word_rows"],archived["extended_donors"],strict=True):
        p,locus,index,word,unfamiliar,final,_,row_score,local_score=entry
        assert lookup.pop((p,locus,index))==(word,final)
        assert unfamiliar==(word not in stock)
        donor=supported[p][word]
        assert old_donor is None or donor is not None
        if donor is None:assert word not in stock
        if not final and unfamiliar:
            state="PREVIOUSLY_TYPED_COVERED" if old_donor is not None else "NEW_UNIT_COVERED" if donor is not None else "STILL_UNSUPPORTED"
            counts[state]+=1
            if donor is None:gains.append(local_score-row_score)
        donors.append(donor)
    assert not lookup and len(donors)==archived["words"]
    assert counts["NEW_UNIT_COVERED"]+counts["STILL_UNSUPPORTED"]==archived["extended_primary"]["n"]
    result=dict(archived)
    result.update(unit_donors=donors,unit_primary=dict(n=len(gains),gain=fsum(gains)),
        unit_transitions=dict(sorted(counts.items())))
    return result

def assess(book,vi,audit):
    cells={g:r["unit_primary"] for g,r in book.items() if r["unit_primary"]["n"]}
    n=sum(r["n"] for r in cells.values())
    support=dict(n=n,groups=len(cells),passes=n>=150 and len(cells)>=20)
    values={g:r["gain"]/r["n"] for g,r in cells.items()}
    test=core.joint.memory.infer(values,2210000+1000*vi,audit,.02) if support["passes"] else dict(status="UNASSESSABLE")
    return dict(support=support,test=test,seed=2210000+1000*vi)

def verdict(views):
    panels=[v["assessment"] for v in views.values()]
    if not all(p["support"]["passes"] for p in panels):return "UNASSESSABLE_UNIT_EDIT_CEILING"
    statuses=[p["test"]["status"] for p in panels]
    if statuses==["POSITIVE"]*2:return "UNIT_EDIT_UNAVAILABLE_INCREMENT"
    if statuses==["NEGATIVE"]*2:return "UNIT_EDIT_UNAVAILABLE_NEGATIVE"
    if statuses==["EQUIVALENT"]*2:return "UNIT_EDIT_INCREMENT_WITHIN_MARGIN"
    return "OPEN_OR_MIXED"

def evaluate(archive,split,folds,audit,budget,checkpoint,owned):
    frames=reference.projected(archive,split,folds,owned)
    assert tuple(archive["word_columns"])==COLUMNS and archive["source_role"]=="DERIVED_E2207_ALL_TRAIN_FRAMES"
    palettes=parameters()
    views,tables={},{}
    for vi,view in enumerate(VIEWS):
        records=frames[view];palette=palettes[view]
        laws,info,tables[view]=reference.spatial.fitted(records,view,audit,budget)
        assert info==archive["views"][view]["fits"]
        groups=defaultdict(list)
        for row in records:groups[row["group"]].append(row)
        book={}
        for fold in range(5):
            stock=laws[fold][1]
            fit_index=None if audit else units_model.UnitEditIndex(stock,palette)
            budget()
            for g,members in sorted(groups.items()):
                if members[0]["fold"]!=fold:continue
                assert g in info[str(fold)]["held"] and g not in info[str(fold)]["train"]
                book[g]=extend_group(members,archive["views"][view]["ledger"][g],stock,palette,fit_index,audit,budget)
                checkpoint(dict(stage="UNIT_EDIT_SUPPORT_GROUP_COMPLETE",view=view,group=g,primary=book[g]["unit_primary"]["n"]))
            fit_index=None
        book=dict(sorted(book.items()))
        reproduced=previous.assess(book,vi,audit)
        maximum=compare(reproduced,archive["views"][view]["assessment"])
        assert maximum<1e-9
        views[view]=dict(frames=records,fits=info,ledger=book,assessment=assess(book,vi,audit),
            typed_reference=archive["views"][view]["assessment"],typed_reference_maximum_error=maximum)
    return dict(outcome=verdict(views),views=views,word_columns=COLUMNS,
        source_policy_counts=archive["source_policy_counts"],protected_access=False,source_role="DERIVED_E2208_ALL_TRAIN_FRAMES",
        original_forecast_numbers_preserved=True,requires_independent_forecast_integrity_verification=True,
        palette_file=PALETTE,palette_sha256=PALETTE_SHA,palettes=palettes,all_segmentations_allowed=True,
        literal_monogram_fallback=True,source_first_MS_words_omitted=True,first_characters_and_N_supplied=True,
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
                role="OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2208_ALL_TRAIN_FRAMES"))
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
