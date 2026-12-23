"""Assess unchanged page-adaptive spelling and recall at supplied original widths."""
from hashlib import sha256
from math import fsum, log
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
from tools import E2216 as previous
from src.statistics import fixed_width_words as model

base,core,schema=previous.base,previous.core,previous.schema
reference=core.reference
files,write,load,read_archive=previous.files,previous.write,previous.load,previous.read_archive
SOURCE={"results/E2216/producer.json.gz":"fe562b8ce5973ba45fc63ecd6b7996837f91e2d1c664dd5d0110d0bf7dddfa8d"}
OWNED_SOURCE="results/E2216/owned/1795106156146805500/producer.json.gz"
OWNED_SHA="2da468afe7896a5d6ccbbb7021368887beeca5cfb9fae576d96ce9fb7b02561e"
OWNED_LAYOUT="results/E2216/owned/1795106156146805500/invented_layout.json"
TABLE_SHA=previous.TABLE_SHA
OWNED_TABLE_SHA=previous.OWNED_TABLE_SHA
OUT="results/E2217"
REG="data/metadata/E2217_registration.json"
PROTOCOL="experiments/E2217_FIXED_WIDTH_SPELLING_PROTOCOL.md"
CODE="tools/E2217.py"
MODELS=("FRESH","COPY")
VIEWS=previous.VIEWS
HARD_SECONDS=900


def projected(archive,split,folds,owned):
    assert archive["source_role"]=="DERIVED_E2215_ALL_TRAIN_FRAMES"
    assert archive["input_container_role"]=="DERIVED_E2212_ALL_TRAIN_FRAMES"
    assert archive["protected_access"] is False and archive["original_table_body_reads"]==0
    for key in ("raw_frames_preserved","N_and_layout_supplied","original_MS_first_words_omitted",
                "word_frozen_page_rows","virtual_record_final_EOS_model_events","common_conditional_spelling_factor"):
        assert archive[key] is True
    frames=schema.projected(archive,split,folds,owned)
    assert all(1<=len(row["text"])<=512 for records in frames.values() for row in records)
    return frames


def forecasts(records,indices,prior,widths,stock,mixture,audit=False):
    panels={name:dict(n=0,sums=[0.,0.]) for name in ("FULL","UNFAMILIAR","FAMILIAR")}
    lookup={(row["page"],row["locus"]):index for row,index in zip(records,indices,strict=True)}
    words=[]
    inherited_local=[]
    for case in reference.cases(records,prior,widths,audit):
        scores=reference.forecast(case,mixture)
        width=case["stopped_width"]/log(2)
        values=[scores[1]-width,scores[2]-width]
        index=lookup[case["record"]["page"],case["record"]["locus"]]
        unfamiliar=case["word"] not in stock
        name="UNFAMILIAR" if unfamiliar else "FAMILIAR"
        panels[name]["n"]+=1
        for mi,value in enumerate(values):
            panels[name]["sums"][mi]+=value
            panels["FULL"]["sums"][mi]+=value
        words.append([index,case["offset"],unfamiliar,values])
        inherited_local.append(values[0]+case["local_width"]/log(2))
    panels["FULL"]["n"]=len(words)
    return panels,words,inherited_local


def group_record(records,indices,saved,prior,widths,stock,mixture,seed,out,key,audit,budget,checkpoint):
    assert saved["record_indices"]==indices
    panels,words,local=forecasts(records,indices,prior,widths,stock,mixture,audit)
    assert len(words)==len(saved["words"])
    for word,score,old in zip(words,local,saved["words"],strict=True):
        assert word[:3]==old[:3]
        base.compare(score,old[3][0])
    observed=base.moments(records,[row["text"] for row in records],stock,audit)
    assert observed==saved["observed"]
    layout=model.shapes(records)
    generation,strings={},{}
    for mi,name in enumerate(MODELS):
        generation[name],strings[name]=[],[]
        for cohort in range(19):
            texts=model.draw(layout,prior,mixture,mi==1,seed+cohort,audit)
            moments=base.moments(records,texts,stock,audit)
            assert [moments[i] for i in (0,1,3,6)]==[observed[i] for i in (0,1,3,6)]
            text="\n".join(texts)
            generation[name].append(dict(sha256=base.digest(text),moments=moments))
            strings[name].append(text)
            checkpoint(dict(stage="SUPPLIED_WIDTH_COHORT_COMPLETE",key=key,model=name,cohort=cohort))
            budget()
    phase="auditor" if audit else "producer"
    assert len(files.encode(strings))<8*1024**2
    write(out+"/generation/"+phase+"/"+key+".json.gz",strings,True)
    return dict(records=len(records),record_indices=indices,words=words,**panels,
                observed=observed,generation=generation,seed=seed,generation_key=key,
                generation_sha256=base.digest(strings),supplied_shape_integrity=True)


def assess(book,view_index,audit=False):
    support=dict(records=sum(row["records"] for row in book.values()),groups=len(book),
        within_pair_groups=sum(row["observed"][3]>0 for row in book.values()),
        adjacent_pair_groups=sum(row["observed"][6]>0 for row in book.values()))
    support["passes"]=min(support["groups"],support["within_pair_groups"],support["adjacent_pair_groups"])>=20 and support["records"]>=200
    forecasts_out={}
    for pi,panel in enumerate(("FULL","UNFAMILIAR","FAMILIAR")):
        cells={group:row[panel] for group,row in book.items() if row[panel]["n"]}
        n=sum(row["n"] for row in cells.values())
        passes=len(cells)>=20 and n>=150
        values={group:(row["sums"][1]-row["sums"][0])/row["n"] for group,row in cells.items()}
        diagnostic=base.estimate(values,2217000+100000*view_index+100*pi,.02,audit) if passes else dict(status="UNASSESSABLE")
        forecasts_out[panel]=dict(n=n,groups=len(cells),passes=passes,inherited_contrast_diagnostic=diagnostic)
    actual=np.mean([base.rates(row["observed"]) for row in book.values()],axis=0)
    generation={}
    for name in MODELS:
        values=np.array([np.mean([base.rates(row["generation"][name][j]["moments"]) for row in book.values()],axis=0)
                         for j in range(19)])
        tests={}
        for i,(metric,margin) in enumerate(zip(base.METRICS,base.MARGINS,strict=True)):
            mean=float(values[:,i].mean())
            low,high=float(values[:,i].min()),float(values[:,i].max())
            tests[metric]=dict(actual=float(actual[i]),mean=mean,range=[low,high],margin=margin,
                passes=bool(low<=actual[i]<=high and abs(mean-actual[i])<=margin),supplied=i==0)
        generation[name]=dict(joint=all(tests[metric]["passes"] for metric in base.METRICS[1:]),tests=tests)
    return dict(support=support,forecasts=forecasts_out,generation=generation)


def verdict(views):
    if not all(data["assessment"]["support"]["passes"] for data in views.values()):
        return "UNASSESSABLE_SUPPLIED_WIDTH_SPELLING"
    adequate=[name for name in MODELS if all(data["assessment"]["generation"][name]["joint"] for data in views.values())]
    if len(adequate)==2:
        return "BOTH_SPELLING_LAWS_JOINT_ADEQUATE"
    if adequate:
        return adequate[0]+"_ONLY_SPELLING_JOINT_ADEQUATE"
    return "NO_TESTED_SPELLING_LAW_JOINT_ADEQUACY"


def evaluate(archive,split,folds,out,audit,owned,budget,checkpoint):
    frames=projected(archive,split,folds,owned)
    views,tables,components={},{},{}
    for view in VIEWS:
        components[view],tables[view]=core.reconstruct(frames[view],audit)
        checkpoint(dict(stage="TABLES_RECONSTRUCTED",view=view))
    table_sha=sha256(gzip.compress(files.encode(tables),mtime=0)).hexdigest()
    assert table_sha==(OWNED_TABLE_SHA if owned else TABLE_SHA),"Original table identity mismatch"
    for vi,view in enumerate(VIEWS):
        records=frames[view]
        book={}
        for gi,group in enumerate(sorted({row["group"] for row in records})):
            indices=[i for i,row in enumerate(records) if row["group"]==group]
            members=[records[i] for i in indices]
            held=members[0]["fold"]
            prior,widths,stock=components[view][held]
            info=archive["views"][view]["fits"][str(held)]
            fitting=[row for row in records if row["fold"] not in (held,(held+1)%5)]
            assert info["model_training_sha256"]==base.digest([row["text"]+" " for row in fitting])
            assert info["stock_sha256"]==base.digest(sorted(stock))
            assert group in info["held"] and group not in info["train"]
            weights=info["mixture"]["weights"]
            assert len(weights)==3 and weights[1]==0 and 0<weights[0]<1 and 0<weights[2]<1
            assert abs(sum(weights)-1)<1e-12
            seed=221700000+1000000*vi+10000*gi
            book[group]=group_record(members,indices,archive["views"][view]["ledger"][group],
                prior,widths,stock,info["mixture"],seed,out,view+"/"+group,audit,budget,checkpoint)
            checkpoint(dict(stage="SUPPLIED_WIDTH_GROUP_COMPLETE",view=view,group=group))
        views[view]=dict(frames=records,fits=archive["views"][view]["fits"],ledger=book,assessment=assess(book,vi,audit))
    adequate=[name for name in MODELS if all(data["assessment"]["generation"][name]["joint"] for data in views.values())]
    return dict(outcome=verdict(views),adequate_laws=adequate,views=views,
        source_role="DERIVED_E2216_ALL_TRAIN_FRAMES",input_container_role=archive["source_role"],
        source_policy_counts=archive["source_policy_counts"],protected_access=False,
        original_table_reconstruction_sha256=table_sha,original_table_body_reads=0,
        raw_frames_preserved=True,original_MS_first_words_omitted=True,word_frozen_page_rows=True,
        virtual_record_final_EOS_model_events=True,N_layout_K_and_individual_widths_supplied=True,
        only_generated_prefix_updates_during_generation=True,prior_COPY_fit_reused_unchanged=True,
        count_row_is_supplied_integrity=True,inherited_forecast_diagnostics_only=True),tables


def run_once(path,expected,split,folds,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak=time.monotonic(),0
    write(out+"/"+phase+"_started.json",dict(freeze_commit=freeze,owned=owned))
    write(out+"/"+phase+"_source_journal.json",dict(path=path,sha256=expected,
          role="OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2216_ALL_TRAIN_FRAMES"))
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
                        for p in (ROOT/out/"generation"/phase).rglob("*.json.gz")})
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
