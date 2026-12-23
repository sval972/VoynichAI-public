"""Locate vocabulary discrepancy along actual and original generated histories."""
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import shutil
import subprocess
import sys
import time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2217 as previous
from tools import vocabulary_history as history
from src.statistics import stopped_word_stock as stock_law

base,core,schema=previous.base,previous.core,previous.schema
model=previous.model
files,write,load,read_archive=previous.files,previous.write,previous.load,previous.read_archive
SOURCE={"results/E2217/producer.json.gz":"07d9a09174deb037d2cdfecb14c8f69d49245b86c57cccc0caa6e6adb039eae1"}
OWNED_SOURCE="results/E2217/owned/1795112412086524200/producer.json.gz"
OWNED_SHA="5257bd70762a0b2edd86a980e62bd59fe99f18a090a04642b0aa0e31ac3c832c"
OWNED_LAYOUT="results/E2217/owned/1795112412086524200/invented_layout.json"
TABLE_SHA=previous.TABLE_SHA
OWNED_TABLE_SHA=previous.OWNED_TABLE_SHA
OUT="results/E2218"
REG="data/metadata/E2218_registration.json"
PROTOCOL="experiments/E2218_VOCABULARY_HISTORY_PROTOCOL.md"
CODE="tools/E2218.py"
MODELS=previous.MODELS
VIEWS=previous.VIEWS
HARD_SECONDS=2400


def projected(archive,split,folds,owned):
    assert archive["source_role"]=="DERIVED_E2216_ALL_TRAIN_FRAMES"
    assert archive["input_container_role"]=="DERIVED_E2215_ALL_TRAIN_FRAMES"
    assert archive["protected_access"] is False and archive["original_table_body_reads"]==0
    for key in ("raw_frames_preserved","N_layout_K_and_individual_widths_supplied",
                "original_MS_first_words_omitted","word_frozen_page_rows",
                "virtual_record_final_EOS_model_events","prior_COPY_fit_reused_unchanged"):
        assert archive[key] is True
    frames=schema.projected(archive,split,folds,owned)
    assert all(1<=len(row["text"])<=512 for records in frames.values() for row in records)
    return frames


def group_record(records,indices,saved,prior,compiled,stock,mixture,out,key,audit,budget,checkpoint):
    assert saved["record_indices"]==indices
    identities=[[index,wi,word not in stock] for index,record in zip(indices,records,strict=True)
                for wi,word in enumerate(record["text"].split(" "))]
    assert identities==[word[:3] for word in saved["words"]]
    original=[row["text"] for row in records]
    observed=base.moments(records,original,stock,audit)
    assert observed==saved["observed"]
    native=history.trace(records,original,prior,compiled,stock,mixture,audit,[word[3] for word in saved["words"]])
    assert native["score_checks"]==observed[1]==len(identities)
    expectations=[identity+[pair] for identity,pair in zip(identities,native["probabilities"],strict=True)]
    totals=[fsum(pair[mi] for pair in native["probabilities"]) for mi in range(2)]
    expected,samples={},{}
    maximum=native["maximum_roundoff"]
    layout=model.shapes(records)
    for mi,name in enumerate(MODELS):
        expected[name],samples[name]=[],[]
        assert len(saved["generation"][name])==19
        for draw in range(19):
            texts=model.draw(layout,prior,mixture,mi==1,saved["seed"]+draw,audit)
            old=saved["generation"][name][draw]
            assert base.digest("\n".join(texts))==old["sha256"],"Original cohort hash mismatch"
            assert base.moments(records,texts,stock,audit)==old["moments"],"Original moments mismatch"
            traced=history.trace(records,texts,prior,compiled,stock,mixture,audit)
            probability=[pair[mi] for pair in traced["probabilities"]]
            assert len(probability)==observed[1]
            maximum=max(maximum,traced["maximum_roundoff"])
            expected[name].append(fsum(probability))
            samples[name].append(probability)
            checkpoint(dict(stage="ORIGINAL_COHORT_EXPECTATION_COMPLETE",key=key,model=name,draw=draw))
            budget()
    phase="auditor" if audit else "producer"
    assert len(files.encode(samples))<8*1024**2
    write(out+"/probabilities/"+phase+"/"+key+".json.gz",samples,True)
    return dict(records=len(records),record_indices=indices,observed=observed,
        native_expectations=expectations,native_expected_sums=totals,generated_expected_sums=expected,
        prior_generation=saved["generation"],original_seed=saved["seed"],probability_key=key,
        original_cohorts_replayed=38,native_score_checks=native["score_checks"],
        maximum_original_score_delta=native["maximum_score_delta"],maximum_roundoff_projection=maximum)


def assess(book,view_index,audit=False):
    support=dict(records=sum(row["records"] for row in book.values()),groups=len(book))
    support["passes"]=support["records"]>=200 and support["groups"]>=20
    models={}
    for mi,name in enumerate(MODELS):
        groups={}
        draws={}
        for group,row in book.items():
            n=row["observed"][1]
            observed=row["observed"][2]/n
            native=row["native_expected_sums"][mi]/n
            generated=fsum(row["generated_expected_sums"][name])/(19*n)
            realized=fsum(cell["moments"][2] for cell in row["prior_generation"][name])/(19*n)
            groups[group]=history.components(observed,native,generated,realized)
            draws[group]=[history.components(observed,native,expected/n,old["moments"][2]/n)
                          for expected,old in zip(row["generated_expected_sums"][name],row["prior_generation"][name],strict=True)]
        primary=base.estimate({group:cell["allocation_minus_history"] for group,cell in groups.items()},
            2218000+100000*view_index+100*mi,.02,audit) if support["passes"] else dict(status="UNASSESSABLE")
        sampling=base.estimate({group:cell["sampling"] for group,cell in groups.items()},
            2218500+100000*view_index+100*mi,.005,audit) if support["passes"] else dict(status="UNASSESSABLE")
        means={key:fsum(row[key] for row in groups.values())/len(groups) for key in next(iter(groups.values()))}
        signs={key:sum(row[key]<0 for row in groups.values()) for key in ("allocation","history","sampling")}
        models[name]=dict(primary=primary,sampling_diagnostic=sampling,means=means,
                          negative_group_counts=signs,group_components=groups,cohort_components=draws)
    return dict(support=support,models=models)


def verdict(views):
    if not all(data["assessment"]["support"]["passes"] for data in views.values()):
        return "UNASSESSABLE_COMPONENT_ATTRIBUTION"
    statuses=[cell["primary"]["status"] for data in views.values() for cell in data["assessment"]["models"].values()]
    if all(status=="POSITIVE" for status in statuses):
        return "OBSERVED_HISTORY_COMPONENT_LARGER"
    if all(status=="NEGATIVE" for status in statuses):
        return "GENERATED_HISTORY_COMPONENT_LARGER"
    if all(status=="EQUIVALENT" for status in statuses):
        return "COMPONENTS_WITHIN_MARGIN"
    return "OPEN_OR_MIXED_COMPONENT_ATTRIBUTION"


def evaluate(archive,split,folds,out,audit,owned,budget,checkpoint):
    frames=projected(archive,split,folds,owned)
    views,tables,components,compiled={},{},{},{}
    for view in VIEWS:
        components[view],tables[view]=core.reconstruct(frames[view],audit)
        compiled[view]={held:stock_law.compile_stock(parts[2],core.reference.ALPHABET)
                        for held,parts in components[view].items()}
        checkpoint(dict(stage="TABLES_AND_STOCK_PATHS_READY",view=view))
    table_sha=sha256(gzip.compress(files.encode(tables),mtime=0)).hexdigest()
    assert table_sha==(OWNED_TABLE_SHA if owned else TABLE_SHA),"Original table identity mismatch"
    for vi,view in enumerate(VIEWS):
        records=frames[view]
        book={}
        for group in sorted({row["group"] for row in records}):
            indices=[i for i,row in enumerate(records) if row["group"]==group]
            members=[records[i] for i in indices]
            held=members[0]["fold"]
            prior,_,stock=components[view][held]
            info=archive["views"][view]["fits"][str(held)]
            fitting=[row for row in records if row["fold"] not in (held,(held+1)%5)]
            assert info["model_training_sha256"]==base.digest([row["text"]+" " for row in fitting])
            assert info["stock_sha256"]==base.digest(sorted(stock))
            assert group in info["held"] and group not in info["train"]
            weights=info["mixture"]["weights"]
            assert weights[1]==0 and 0<weights[0]<1 and 0<weights[2]<1 and abs(sum(weights)-1)<1e-12
            book[group]=group_record(members,indices,archive["views"][view]["ledger"][group],prior,
                compiled[view][held],stock,info["mixture"],out,view+"/"+group,audit,budget,checkpoint)
            checkpoint(dict(stage="VOCABULARY_COMPONENT_GROUP_COMPLETE",view=view,group=group))
        views[view]=dict(frames=records,fits=archive["views"][view]["fits"],ledger=book,
            prior_joint_panel=archive["views"][view]["assessment"]["generation"],assessment=assess(book,vi,audit))
    return dict(outcome=verdict(views),views=views,prior_E2217_outcome=archive["outcome"],
        source_role="DERIVED_E2217_ALL_TRAIN_FRAMES",input_container_role=archive["source_role"],
        source_policy_counts=archive["source_policy_counts"],protected_access=False,
        original_table_reconstruction_sha256=table_sha,original_table_body_reads=0,
        original_generation_sidecar_body_reads=0,raw_frames_preserved=True,
        N_layout_K_and_individual_widths_supplied=True,original_MS_first_words_omitted=True,
        original_nineteen_cohorts_exactly_replayed=True,model_parameter_changes=0,
        fitting_vocabulary_additions=0,new_random_cohorts=0),tables


def run_once(path,expected,split,folds,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak=time.monotonic(),0
    write(out+"/"+phase+"_started.json",dict(freeze_commit=freeze,owned=owned))
    write(out+"/"+phase+"_source_journal.json",dict(path=path,sha256=expected,
          role="OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2217_ALL_TRAIN_FRAMES"))
    def budget():
        nonlocal peak
        peak=max(peak,files.working_set())
        assert peak<768*1024**2 and time.monotonic()-start<HARD_SECONDS,"time or memory cap"
    try:
        with (ROOT/out/(phase+"_progress.jsonl")).open("xb") as stream:
            def checkpoint(value):
                stream.write(files.encode(value))
                stream.flush()
                assert stream.tell()<1024**2
                budget()
            result,tables=evaluate(read_archive(path,expected),split,folds,out,audit,owned,budget,checkpoint)
        assert len(files.encode(result))<12*1024**2 and len(files.encode(tables))<8*1024**2
        output=out+("/auditor_candidate.json.gz" if audit else "/producer.json.gz")
        table_path=out+"/"+phase+"_model_tables.json.gz"
        write(output,result,True)
        write(table_path,tables,True)
        outputs={output:files.digest(ROOT/output),table_path:files.digest(ROOT/table_path)}
        outputs.update({p.relative_to(ROOT).as_posix():files.digest(p)
                        for p in (ROOT/out/"probabilities"/phase).rglob("*.json.gz")})
        receipt=dict(status="CANDIDATE_UNVERIFIED" if audit else "COMPLETE",outcome=result["outcome"],
            freeze_commit=freeze,sources_consumed=[path],seconds=time.monotonic()-start,
            peak_working_set_bytes=peak,outputs=outputs)
        if audit:
            write(out+"/auditor_candidate.json",receipt)
            production=load(out+"/producer_complete.json")
            assert production["status"]=="COMPLETE" and production["freeze_commit"]==freeze
            assert all(files.digest(ROOT/p)==h for p,h in production["outputs"].items())
            maximum=base.compare(read_archive(out+"/producer.json.gz",production["outputs"][out+"/producer.json.gz"]),result)
            maximum=base.compare(read_archive(out+"/producer_model_tables.json.gz",production["outputs"][out+"/producer_model_tables.json.gz"]),tables,"tables",maximum)
            for probability_path in sorted((ROOT/out/"probabilities"/"producer").rglob("*.json.gz")):
                relative=probability_path.relative_to(ROOT/out/"probabilities"/"producer").as_posix()
                left=probability_path.relative_to(ROOT).as_posix()
                right=out+"/probabilities/auditor/"+relative
                maximum=base.compare(read_archive(left,production["outputs"][left]),
                                     read_archive(right,outputs[right]),"probabilities."+relative,maximum)
            receipt.update(status="AUDIT_PASS",maximum_audit_delta=maximum)
        assert sum(p.stat().st_size for p in (ROOT/out).rglob("*") if p.is_file())<256*1024**2
        budget()
        receipt.update(seconds=time.monotonic()-start,peak_working_set_bytes=peak)
        write(out+"/"+phase+"_complete.json",receipt)
        return receipt
    except BaseException as error:
        import traceback
        write(out+"/"+phase+"_original_failure.json",dict(type=type(error).__name__,error=str(error),
              traceback=traceback.format_exc(),sources_consumed=[path],seconds=time.monotonic()-start,
              peak_working_set_bytes=peak))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    write(out+"/started.json",dict(actual_payload_reads=0,protected_payload_reads=0))
    assert load(OUT+"/preparation/final/qualification.json")["status"]=="PASS"
    path=out+"/invented_prior_result.json.gz"
    shutil.copyfile(ROOT/OWNED_SOURCE,ROOT/path)
    packet=load(OWNED_LAYOUT)
    write(out+"/invented_layout.json",packet)
    p=run_once(path,OWNED_SHA,packet["split"],packet["folds"],out,False,"0"*40,True)
    a=run_once(path,OWNED_SHA,packet["split"],packet["folds"],out,True,"0"*40,True)
    write(out+"/qualification.json",dict(status="PASS",producer=p,auditor=a,
                                        actual_payload_reads=0,protected_payload_reads=0))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    registration=load(REG)
    assert registration["source"]==SOURCE and not set(SOURCE)&set(registration["bindings"])
    assert all(files.digest(ROOT/path)==expected for path,expected in registration["bindings"].items())
    assert load(registration["qualification"])["status"]=="PASS"
    assert subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,CODE,PROTOCOL):
        assert sha256(subprocess.check_output(["git","show",freeze+":"+path],cwd=ROOT)).hexdigest()==files.digest(ROOT/path)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS")
        return
    audit="--audit" in sys.argv
    phase="auditor" if audit else "producer"
    assert not (ROOT/OUT/(phase+"_started.json")).exists()
    if audit:
        production=load(OUT+"/producer_complete.json")
        assert production["status"]=="COMPLETE" and production["freeze_commit"]==freeze
        assert all(files.digest(ROOT/path)==expected for path,expected in production["outputs"].items())
    path,expected=next(iter(SOURCE.items()))
    split,folds=schema.markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(path,expected,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
