"""Evaluate reserve-fitted vocabulary propensity at the original supplied widths."""
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import io
import json
import subprocess
import sys
import time

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2218 as previous
from tools import vocabulary_calibration as study

base,core,schema=previous.base,previous.core,previous.schema
files,write,load=previous.files,previous.write,previous.load
SOURCE={"results/E2218/producer.json.gz":"3ebe87e57ef5e41a55c94acb16d88b3200d39243a08d5023c52f3b1f6d2560ef"}
OWNED_SOURCE="results/E2218/owned/1795117253143667900/producer.json.gz"
OWNED_SHA="b09dc64f8b90f723e90fc5e8b06de7ef6a9a5cea27411f79e35307e9be383215"
OWNED_LAYOUT="results/E2218/owned/1795117253143667900/invented_layout.json"
OUT="results/E2220"
REG="data/metadata/E2220_registration.json"
CODE="tools/E2220.py"
PROTOCOL="experiments/E2220_VOCABULARY_CALIBRATION_PROTOCOL.md"
VIEWS=previous.VIEWS
HARD_SECONDS=2400


def read_archive(path,expected):
    raw=(ROOT/path).read_bytes()
    assert len(raw)<16*1024**2 and sha256(raw).hexdigest()==expected
    with gzip.GzipFile(fileobj=io.BytesIO(raw)) as stream:
        data=stream.read(24*1024**2+1)
    assert len(data)<24*1024**2
    return json.loads(data)


def assess(book,view_index,audit=False):
    support=dict(records=sum(row["records"] for row in book.values()),groups=len(book),
        within_pair_groups=sum(row["observed"][3]>0 for row in book.values()),
        adjacent_pair_groups=sum(row["observed"][6]>0 for row in book.values()))
    support["passes"]=(min(support["groups"],support["within_pair_groups"],
                           support["adjacent_pair_groups"])>=20 and support["records"]>=200)
    actual=np.mean([base.rates(row["observed"]) for row in book.values()],axis=0)
    draws=np.array([np.mean([base.rates(row["generation"][draw]["moments"])
                            for row in book.values()],axis=0) for draw in range(19)])
    tests={}
    for index,(metric,margin) in enumerate(zip(base.METRICS,base.MARGINS,strict=True)):
        mean=float(draws[:,index].mean())
        low,high=float(draws[:,index].min()),float(draws[:,index].max())
        tests[metric]=dict(actual=float(actual[index]),mean=mean,range=[low,high],margin=margin,
            passes=bool(low<=actual[index]<=high and abs(mean-actual[index])<=margin),supplied=index==0)
    forecasts={}
    for pi,panel in enumerate(("FULL","UNFAMILIAR","FAMILIAR")):
        cells={group:row[panel] for group,row in book.items() if row[panel]["n"]}
        n=sum(row["n"] for row in cells.values())
        passes=len(cells)>=20 and n>=150
        values={group:(row["sums"][1]-row["sums"][0])/row["n"] for group,row in cells.items()}
        forecasts[panel]=dict(n=n,groups=len(cells),passes=passes,
            diagnostic=base.estimate(values,2220100+100000*view_index+100*pi,.005,audit)
            if passes else dict(status="UNASSESSABLE"))
    components={}
    for group,row in book.items():
        n=row["observed"][1]
        components[group]=previous.history.components(row["observed"][2]/n,
            fsum(word[4] for word in row["words"])/n,
            fsum(cell["expected_unfamiliar"] for cell in row["generation"])/(19*n),
            fsum(cell["moments"][2] for cell in row["generation"])/(19*n))
    means={name:fsum(value[name] for value in components.values())/len(components)
           for name in next(iter(components.values()))}
    return dict(support=support,forecasts=forecasts,tests=tests,
                vocabulary_diagnostic=dict(group_components=components,means=means),
                joint=all(tests[metric]["passes"] for metric in base.METRICS[1:]))


def verdict(views):
    panels=[view["assessment"] for view in views.values()]
    if not all(panel["support"]["passes"] for panel in panels):
        return "UNASSESSABLE_VOCABULARY_CALIBRATION"
    if not all(panel["tests"]["UNFAMILIAR"]["passes"] for panel in panels):
        return "VOCABULARY_CALIBRATION_NOT_TRANSPORTED"
    if all(panel["joint"] for panel in panels):
        return "CALIBRATED_JOINT_SPELLING_ADEQUACY"
    return "MASS_CALIBRATION_INSUFFICIENT_FOR_JOINT_SPELLING"


def group_record(records,indices,saved,prior,stock,compiled,offset,seed,out,key,audit,budget,checkpoint):
    assert saved["record_indices"]==indices
    traced=study.trace(records,prior,stock,compiled,offset,audit,budget)
    lookup={row["locus"]:index for index,row in zip(indices,records,strict=True)}
    words=[[lookup[row[0]],*row[1:]] for row in traced]
    assert [row[:3] for row in words]==[row[:3] for row in saved["native_expectations"]]
    maximum=base.compare([row[3] for row in words],
                         [row[3][0] for row in saved["native_expectations"]])
    panels={name:dict(n=0,sums=[0.,0.]) for name in ("FULL","UNFAMILIAR","FAMILIAR")}
    for row in words:
        selected="UNFAMILIAR" if row[2] else "FAMILIAR"
        for panel in ("FULL",selected):
            panels[panel]["n"]+=1
            for index in (0,1):
                panels[panel]["sums"][index]+=row[5+index]
    actual=[row["text"] for row in records]
    observed=base.moments(records,actual,stock,audit)
    assert observed==saved["observed"]
    strings,generation=[],[]
    for draw in range(19):
        generated=study.draw(records,prior,stock,compiled,offset,seed+draw,audit,budget)
        moments=base.moments(records,generated["texts"],stock,audit)
        assert [moments[i] for i in (0,1,3,6)]==[observed[i] for i in (0,1,3,6)]
        assert moments[2]==generated["generated_unfamiliar"]
        text="\n".join(generated["texts"])
        strings.append(text)
        generation.append(dict(sha256=base.digest(text),moments=moments,
            base_attempts=generated["base_attempts"],
            positive_complement_fallbacks=generated["positive_complement_fallbacks"],
            expected_unfamiliar=generated["expected_unfamiliar"]))
        checkpoint(dict(stage="CALIBRATED_COHORT_COMPLETE",key=key,draw=draw))
    phase="auditor" if audit else "producer"
    assert len(files.encode(strings))<8*1024**2
    write(out+"/generation/"+phase+"/"+key+".json.gz",strings,True)
    return dict(records=len(records),record_indices=indices,words=words,**panels,
        observed=observed,generation=generation,seed=seed,generation_key=key,
        generation_sha256=base.digest(strings),supplied_shape_integrity=True,
        maximum_original_unfamiliar_probability_delta=maximum[0],
        prior_generation=saved["prior_generation"])


def evaluate(archive,split,folds,out,audit,owned,budget,checkpoint):
    frames=study.projected(archive,split,folds,owned)
    views,tables,components,fits={},{},{},{}
    valid=True
    for view in VIEWS:
        components[view],tables[view]=core.reconstruct(frames[view],audit)
        fits[view]={}
        for held,(prior,_,stock) in components[view].items():
            info=archive["views"][view]["fits"][str(held)]
            fitting=[row for row in frames[view] if row["fold"] not in (held,(held+1)%5)]
            assert info["model_training_sha256"]==base.digest([row["text"]+" " for row in fitting])
            assert info["stock_sha256"]==base.digest(sorted(stock))
            compiled=study.model.compile_stock(stock,prior.alphabet)
            reserved=[row for row in frames[view] if row["fold"]==(held+1)%5]
            fitted=study.reserve_offset(reserved,prior,stock,compiled,audit,budget)
            valid &= fitted["status"]=="FINITE_OFFSET" and fitted["support"]["passes"]
            fits[view][held]=(fitted,compiled)
            checkpoint(dict(stage="RESERVE_OFFSET_COMPLETE",view=view,fold=held,status=fitted["status"]))
    table_sha=sha256(gzip.compress(files.encode(tables),mtime=0)).hexdigest()
    assert table_sha==(previous.OWNED_TABLE_SHA if owned else previous.TABLE_SHA)
    for vi,view in enumerate(VIEWS):
        book={}
        if valid:
            for gi,group in enumerate(sorted({row["group"] for row in frames[view]})):
                indices=[i for i,row in enumerate(frames[view]) if row["group"]==group]
                records=[frames[view][i] for i in indices]
                held=records[0]["fold"]
                prior,_,stock=components[view][held]
                fitted,compiled=fits[view][held]
                info=archive["views"][view]["fits"][str(held)]
                assert group in info["held"] and group not in info["train"]+info["calibration"]
                book[group]=group_record(records,indices,archive["views"][view]["ledger"][group],
                    prior,stock,compiled,fitted["offset"],222000000+100000*vi+100*gi,
                    out,view+"/"+group,audit,budget,checkpoint)
                checkpoint(dict(stage="CALIBRATED_GROUP_COMPLETE",view=view,group=group))
        views[view]=dict(frames=frames[view],base_fits=archive["views"][view]["fits"],
            calibration_fits={str(held):entry[0] for held,entry in fits[view].items()},
            ledger=book,prior_joint_panel=archive["views"][view]["prior_joint_panel"],
            assessment=assess(book,vi,audit) if valid else dict(support=dict(passes=False)))
    return dict(outcome=verdict(views),views=views,source_role="DERIVED_E2218_ALL_TRAIN_FRAMES",
        input_container_role=archive["source_role"],source_policy_counts=archive["source_policy_counts"],
        protected_access=False,original_table_reconstruction_sha256=table_sha,
        original_table_body_reads=0,original_generation_sidecar_body_reads=0,
        raw_frames_preserved=True,original_MS_first_words_omitted=True,
        N_layout_K_and_individual_widths_supplied=True,base_model_parameter_changes=0,
        fitting_vocabulary_additions=0,added_reserve_offset_parameters=10 if valid else None,
        word_frozen_page_rows=True,virtual_record_final_EOS_model_events=True,
        prior_reference_panels_preserved=True,prior_scores_decoded_declared_reused=True),tables


def run_once(path,expected,split,folds,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    assert not (ROOT/out/(phase+"_started.json")).exists()
    start,peak=time.monotonic(),0
    write(out+"/"+phase+"_started.json",dict(freeze_commit=freeze,owned=owned))
    write(out+"/"+phase+"_source_journal.json",dict(path=path,sha256=expected,
        role="OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2218_ALL_TRAIN_FRAMES"))
    def budget():
        nonlocal peak
        peak=max(peak,files.working_set())
        assert peak<768*1024**2 and time.monotonic()-start<HARD_SECONDS,"time or memory cap"
    try:
        with (ROOT/out/(phase+"_progress.jsonl")).open("xb") as stream:
            def checkpoint(value):
                stream.write(files.encode(value));stream.flush()
                assert stream.tell()<1024**2
                budget()
            result,tables=evaluate(read_archive(path,expected),split,folds,out,audit,owned,budget,checkpoint)
        assert len(files.encode(result))<24*1024**2 and len(files.encode(tables))<8*1024**2
        output=out+("/auditor_candidate.json.gz" if audit else "/producer.json.gz")
        table_path=out+"/"+phase+"_model_tables.json.gz"
        write(output,result,True)
        write(table_path,tables,True)
        outputs={name:files.digest(ROOT/name) for name in (output,table_path)}
        outputs.update({p.relative_to(ROOT).as_posix():files.digest(p)
                        for p in (ROOT/out/"generation"/phase).rglob("*.json.gz")})
        receipt=dict(status="CANDIDATE_UNVERIFIED" if audit else "COMPLETE",
            outcome=result["outcome"],freeze_commit=freeze,outputs=outputs,sources_consumed=[path],
            seconds=time.monotonic()-start,peak_working_set_bytes=peak)
        if audit:
            write(out+"/auditor_candidate.json",receipt)
            production=load(out+"/producer_complete.json")
            assert production["status"]=="COMPLETE" and production["freeze_commit"]==freeze
            assert all(files.digest(ROOT/name)==digest for name,digest in production["outputs"].items())
            maximum=base.compare(read_archive(out+"/producer.json.gz",
                production["outputs"][out+"/producer.json.gz"]),result)
            maximum=base.compare(read_archive(out+"/producer_model_tables.json.gz",
                production["outputs"][out+"/producer_model_tables.json.gz"]),
                read_archive(table_path,outputs[table_path]),"tables",maximum)
            receipt.update(status="AUDIT_PASS",maximum_audit_delta=maximum)
        assert sum(p.stat().st_size for p in (ROOT/out).rglob("*") if p.is_file())<128*1024**2
        budget()
        receipt.update(seconds=time.monotonic()-start,peak_working_set_bytes=peak)
        write(out+"/"+phase+"_complete.json",receipt)
        return receipt
    except BaseException as error:
        import traceback
        write(out+"/"+phase+"_original_failure.json",dict(type=type(error).__name__,
            error=str(error),traceback=traceback.format_exc(),sources_consumed=[path],
            seconds=time.monotonic()-start,peak_working_set_bytes=peak))
        raise


def main():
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
    if audit:
        receipt=load(OUT+"/producer_complete.json")
        assert receipt["status"]=="COMPLETE" and receipt["freeze_commit"]==freeze
        assert all(files.digest(ROOT/path)==expected for path,expected in receipt["outputs"].items())
    split,folds=schema.markers.aligned.edit.coverage.setup.layout_metadata()
    path,expected=next(iter(SOURCE.items()))
    print(json.dumps(run_once(path,expected,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
