"""Compare spelling-driven widths with both fixed ending-aware width references."""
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
from tools import E2215 as previous
from tools.benchmark_endogenous_width import draw
from src.statistics import endogenous_width_words as model

base, core, schema = previous.base, previous.core, previous.schema
files, write, load, read_archive = previous.files, previous.write, previous.load, previous.read_archive
SOURCE={"results/E2215/producer.json.gz":"b2fb7b62e2238f70bb4cda1beb91c2f483930f13655a80f837cf5e5025c21537"}
OWNED_SOURCE="results/E2215/owned/1795102386450865700/producer.json.gz"
OWNED_SHA="fe232ae1714aa3e75429a6c1b2ee85be8bbb00e993d44dfc2b315480740b29d3"
OWNED_LAYOUT="results/E2215/owned/1795102386450865700/invented_layout.json"
TABLE_SHA=previous.TABLE_SHA
OWNED_TABLE_SHA=previous.OWNED_TABLE_SHA
OUT="results/E2216"
REG="data/metadata/E2216_registration.json"
PROTOCOL="experiments/E2216_ENDOGENOUS_WIDTH_PROTOCOL.md"
CODE="tools/E2216.py"
MODELS=("LOCAL","RENEWAL","ENDOGENOUS")
VIEWS=previous.VIEWS
HARD_SECONDS=2400


def projected(archive,split,folds,owned):
    assert archive["source_role"]=="DERIVED_E2212_ALL_TRAIN_FRAMES"
    assert archive["input_container_role"]=="DERIVED_E2211_ALL_TRAIN_FRAMES"
    assert archive["protected_access"] is False
    assert archive["original_table_body_reads"]==0
    for key in ("raw_frames_preserved","N_and_layout_supplied","original_MS_first_words_omitted",
                "word_frozen_page_rows","virtual_record_final_EOS_model_events"):
        assert archive[key] is True
    frames=schema.projected(archive,split,folds,owned)
    assert all(1<=len(row["text"])<=model.MAX_EXTENT for rows in frames.values() for row in rows)
    return frames


def forecasts(records,indices,prior,widths,stock,audit=False):
    panels={name:dict(n=0,sums=[0.,0.,0.]) for name in ("FULL","UNFAMILIAR","FAMILIAR")}
    words=[]
    page=None
    for index,record in zip(indices,records,strict=True):
        if record["page"]!=page:
            rows=model.WordRows(prior,audit)
            page=record["page"]
        rows.reset_context()
        remaining=len(record["text"])
        for wi,word in enumerate(record["text"].split(" ")):
            intrinsic,_=model.width_log_probability(rows,len(word),remaining,audit)
            local=widths.log_probability(len(word),remaining,False)
            renewal=widths.log_probability(len(word),remaining,True)
            _,spelling=rows.probability_pair(word)
            scores=[(spelling+value)/log(2) for value in (local,renewal,intrinsic)]
            changes=[(intrinsic-local)/log(2),(intrinsic-renewal)/log(2)]
            assert max(abs(scores[2]-scores[i]-changes[i]) for i in (0,1))<1e-9
            unfamiliar=word not in stock
            name="UNFAMILIAR" if unfamiliar else "FAMILIAR"
            panels[name]["n"]+=1
            for mi,value in enumerate(scores):
                panels[name]["sums"][mi]+=value
                panels["FULL"]["sums"][mi]+=value
            words.append([index,wi,unfamiliar,scores,changes])
            remaining-=len(word)+(len(word)<remaining)
        assert remaining==0
    panels["FULL"]["n"]=sum(len(record["text"]) for record in records)
    return panels,words


def group_record(records,indices,saved,prior,widths,stock,seed,out,key,audit,budget,checkpoint):
    assert saved["record_indices"]==indices
    panels,words=forecasts(records,indices,prior,widths,stock,audit)
    assert len(words)==len(saved["words"])==len(saved["inherited_word_forecasts"])
    for word,local,diagonal in zip(words,saved["words"],saved["inherited_word_forecasts"],strict=True):
        assert word[:3]==local[:3]==diagonal[:3]
        base.compare(word[3][0],local[3][0])
        base.compare(word[3][1],diagonal[3][1])
    observed=base.moments(records,[row["text"] for row in records],stock,audit)
    assert observed==saved["observed"]
    generation=dict(LOCAL=saved["generation"]["END_ONLY"],
                    RENEWAL=saved["inherited_generation"]["STOPPED"],ENDOGENOUS=[])
    strings=[]
    for cohort in range(19):
        texts=draw(records,prior,seed+cohort,audit)
        text="\n".join(texts)
        generation["ENDOGENOUS"].append(dict(sha256=base.digest(text),
                                             moments=base.moments(records,texts,stock,audit)))
        strings.append(text)
        checkpoint(dict(stage="ENDOGENOUS_COHORT_COMPLETE",key=key,cohort=cohort))
        budget()
    phase="auditor" if audit else "producer"
    assert len(files.encode(strings))<8*1024**2
    write(out+"/generation/"+phase+"/"+key+".json.gz",strings,True)
    return dict(records=len(records),record_indices=indices,words=words,**panels,
                observed=observed,generation=generation,seed=seed,generation_key=key,
                generation_sha256=base.digest(strings))


def assess(book,view_index,audit=False):
    support=dict(records=sum(row["records"] for row in book.values()),groups=len(book))
    support["passes"]=support["records"]>=200 and support["groups"]>=20
    forecasts_out={}
    for pi,panel in enumerate(("FULL","UNFAMILIAR","FAMILIAR")):
        cells={group:row[panel] for group,row in book.items() if row[panel]["n"]}
        n=sum(row["n"] for row in cells.values())
        passes=len(cells)>=20 and (support["records"]>=200 if panel=="FULL" else n>=150)
        comparisons={}
        for ci,name in enumerate(("ENDOGENOUS_LOCAL","ENDOGENOUS_RENEWAL")):
            values={group:(row["sums"][2]-row["sums"][ci])/row["n"] for group,row in cells.items()}
            comparisons[name]=base.estimate(values,2216000+100000*view_index+100*pi+ci,
                .005 if panel=="FULL" else .02,audit) if passes else dict(status="UNASSESSABLE")
        forecasts_out[panel]=dict(n=n,groups=len(cells),passes=passes,comparisons=comparisons)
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
                              passes=bool(low<=actual[i]<=high and abs(mean-actual[i])<=margin))
        generation[name]=dict(joint=all(cell["passes"] for cell in tests.values()),tests=tests)
    count_errors={}
    for group,row in book.items():
        actual_count=base.rates(row["observed"])[0]
        errors=[abs(fsum(base.rates(c["moments"])[0] for c in row["generation"][name])/19-actual_count)
                for name in MODELS]
        count_errors[group]=dict(errors=errors,improvement=min(errors[:2])-errors[2])
    secondary=base.estimate({g:cell["improvement"] for g,cell in count_errors.items()},
                           2216900+100000*view_index,.05,audit) if support["passes"] else dict(status="UNASSESSABLE")
    return dict(support=support,forecasts=forecasts_out,generation=generation,
                secondary_count_error_improvement=secondary,group_count_errors=count_errors)


def verdict(views):
    assessments=[data["assessment"] for data in views.values()]
    if not all(data["support"]["passes"] for data in assessments):
        return "UNASSESSABLE_WIDTH_COMPARISON"
    statuses=[cell["status"] for data in assessments for cell in data["forecasts"]["FULL"]["comparisons"].values()]
    if all(status=="POSITIVE" for status in statuses):
        return "ENDOGENOUS_WIDTH_FORECAST_ADVANTAGE"
    if all(status=="NEGATIVE" for status in statuses):
        return "EXOGENOUS_WIDTH_FORECAST_ADVANTAGE"
    if all(status=="EQUIVALENT" for status in statuses):
        return "WIDTH_FORECASTS_WITHIN_MARGIN"
    return "OPEN_OR_MIXED_WIDTH_FORECASTS"


def evaluate(archive,split,folds,out,audit,owned,budget,checkpoint):
    frames=projected(archive,split,folds,owned)
    views,tables={},{}
    components={}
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
            seed=221600000+1000000*vi+10000*gi
            book[group]=group_record(members,indices,archive["views"][view]["ledger"][group],
                prior,widths,stock,seed,out,view+"/"+group,audit,budget,checkpoint)
            checkpoint(dict(stage="ENDOGENOUS_GROUP_COMPLETE",view=view,group=group))
        assessment=assess(book,vi,audit)
        old=archive["views"][view]["assessment"]
        assert assessment["generation"]["LOCAL"]==old["generation"]["END_ONLY"]
        views[view]=dict(frames=records,fits=archive["views"][view]["fits"],ledger=book,assessment=assessment)
    adequate=[name for name in MODELS if all(data["assessment"]["generation"][name]["joint"] for data in views.values())]
    return dict(outcome=verdict(views),adequate_laws=adequate,
        adequacy_outcome="JOINT_ADEQUACY" if adequate else "NO_TESTED_JOINT_GENERATOR",
        source_role="DERIVED_E2215_ALL_TRAIN_FRAMES",input_container_role=archive["source_role"],
        views=views,source_policy_counts=archive["source_policy_counts"],protected_access=False,
        original_table_reconstruction_sha256=table_sha,original_table_body_reads=0,
        raw_frames_preserved=True,N_and_layout_supplied=True,original_MS_first_words_omitted=True,
        word_frozen_page_rows=True,virtual_record_final_EOS_model_events=True,
        common_conditional_spelling_factor=True,only_width_forecast_factor_changes=True,
        inherited_reference_forecasts_and_generation_explicit=True,
        uncertainty_conditioned_on_fits_and_nineteen_draws=True),tables


def run_once(path,expected,split,folds,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak=time.monotonic(),0
    write(out+"/"+phase+"_started.json",dict(freeze_commit=freeze,owned=owned))
    write(out+"/"+phase+"_source_journal.json",dict(path=path,sha256=expected,
          role="OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2215_ALL_TRAIN_FRAMES"))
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
    assert load(OUT+"/preparation/final_repair1/qualification.json")["status"]=="PASS"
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
