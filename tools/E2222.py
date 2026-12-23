"""Compare fixed fitting-frequency production with completed recent-word references."""
from hashlib import sha256
from math import fsum, log
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2221 as previous
from tools import fitting_frequency as study

base, core, schema = previous.base, previous.core, previous.schema
files, write, load, read_archive = previous.files, previous.write, previous.load, previous.read_archive
SOURCE = {"results/E2221/producer.json.gz":
          "0b318804f989dfbb388ead3d82a6076b1999e5e02df08268c70f996a4c1f5d55"}
OWNED_SOURCE = "results/E2221/owned/1795135442959876600/producer.json.gz"
OWNED_SHA = "42175c5573767485798e9989d417b94b90ef7414a8976f0edcbef17e1e01e085"
OWNED_LAYOUT = "results/E2221/owned/1795135442959876600/invented_layout.json"
OUT = "results/E2222"
REG = "data/metadata/E2222_registration.json"
CODE = "tools/E2222.py"
PROTOCOL = "experiments/E2222_FITTING_FREQUENCY_PROTOCOL.md"
VIEWS = previous.VIEWS
MODELS = (*previous.MODELS, "FREQUENCY")
CONTRASTS = (("FREQUENCY_SUBSTITUTION",3,2), ("FREQUENCY_EXACT",3,1),
             ("FREQUENCY_BASE",3,0))
HARD_SECONDS = 2400


def decoded(vector):
    return np.array([-np.inf if value is None else value for value in vector])


def verdict(views):
    panels = [view["assessment"] for view in views.values()]
    if not all(panel["support"]["passes"] and panel["forecasts"]["FULL"]["passes"]
               for panel in panels):
        return "UNASSESSABLE_FITTING_FREQUENCY"
    def status(contrast, wanted):
        return all(panel["forecasts"]["FULL"]["tests"][contrast]["status"] == wanted
                   for panel in panels)
    joint = all(panel["generation"]["FREQUENCY"]["joint"] for panel in panels)
    if status("FREQUENCY_SUBSTITUTION","POSITIVE") and status("FREQUENCY_BASE","POSITIVE"):
        return "FREQUENCY_PREDICTIVE_AND_JOINT" if joint else "FREQUENCY_PREDICTIVE_ONLY"
    if status("FREQUENCY_SUBSTITUTION","NEGATIVE"):
        return "RECENT_REUSE_PREDICTIVE_ONLY"
    if joint:
        return "FREQUENCY_JOINT_WITH_UNRESOLVED_RANK"
    if status("FREQUENCY_SUBSTITUTION","EQUIVALENT"):
        return "FREQUENCY_RECENT_EQUIVALENT"
    return "NO_DISCRIMINATING_COMPLETE_FREQUENCY_MODEL"


def score_panels(words):
    panels = {name:dict(n=0,sums=[0.,0.,0.,0.])
              for name in ("FULL","UNFAMILIAR","FAMILIAR")}
    for word in words:
        for panel in ("FULL","UNFAMILIAR" if word["unknown"] else "FAMILIAR"):
            panels[panel]["n"] += 1
            for index,value in enumerate(word["scores"]):
                panels[panel]["sums"][index] += value
    return panels


def group_record(records, indices, saved, prior, index, offset, weights,
                 seed, out, key, audit, budget, checkpoint):
    assert saved["record_indices"] == indices
    traced = study.trace(records,prior,index,offset,audit,budget)
    words = []
    maximum = [0.,""]
    for row,old in zip(traced,saved["words"],strict=True):
        assert (row["locus"],row["position"],row["unknown"]) == (
            old["locus"],old["position"],old["unknown"])
        maximum = base.compare([row["unknown_probability"],row["components"][0]/log(2)],
            [old["unknown_probability"],old["scores"][0]],row["locus"],maximum)
        score = study.model.log_mixture(decoded(row["components"]),weights)/log(2)
        if row["unknown"]:
            assert abs(score-old["scores"][0]) < 1e-9
        words.append(dict(old,frequency_components=row["components"],scores=old["scores"]+[score]))
    observed = base.moments(records,[record["text"] for record in records],index.stock,audit)
    assert observed == saved["observed"]
    generation = dict(saved["generation"])
    generation["FREQUENCY"] = []
    strings = []
    for draw in range(19):
        generated = study.draw(records,prior,index,offset,weights,seed+draw,audit,budget)
        text = "\n".join(generated.pop("texts"))
        moments = base.moments(records,text.split("\n"),index.stock,audit)
        assert [moments[i] for i in (0,1,3,6)] == [observed[i] for i in (0,1,3,6)]
        assert moments[2] == generated["generated_unfamiliar"]
        strings.append(text)
        generation["FREQUENCY"].append(dict(generated,moments=moments,sha256=base.digest(text)))
        checkpoint(dict(stage="FREQUENCY_COHORT_COMPLETE",key=key,draw=draw))
    phase = "auditor" if audit else "producer"
    assert len(files.encode(strings)) < 8*1024**2
    write(out+"/generation/"+phase+"/"+key+".json.gz",strings,True)
    return dict(records=len(records),record_indices=indices,words=words,**score_panels(words),
        observed=observed,generation=generation,seed=seed,generation_key=key,
        generation_sha256=base.digest(strings),new_generation_model="FREQUENCY",
        reference_seed=saved["seed"],reference_generation_sha256=base.digest(saved["generation"]),
        original_reference_string_digest=saved["generation_sha256"],
        maximum_original_class_and_BASE_score_delta=maximum[0],supplied_shape_integrity=True)


def evaluate(archive, split, folds, out, audit, owned, budget, checkpoint):
    frames = study.projected(archive,split,folds,owned)
    views,tables = {},{}
    for vi,view in enumerate(VIEWS):
        components,tables[view] = core.reconstruct(frames[view],audit)
        fitted = {}
        reference_fits = {}
        for held,(prior,_,stock) in components.items():
            info = archive["views"][view]["base_fits"][str(held)]
            fitting = [row for row in frames[view] if row["fold"] not in (held,(held+1)%5)]
            assert info["model_training_sha256"] == base.digest([row["text"]+" " for row in fitting])
            assert info["stock_sha256"] == base.digest(sorted(stock))
            index = study.fitting_index(frames[view],held,prior.alphabet,audit)
            assert index.stock == stock
            calibration = archive["views"][view]["calibration_fits"][str(held)]
            assert calibration["status"] == "FINITE_OFFSET" and calibration["support"]["passes"]
            offset = calibration["offset"]
            reserved = [row for row in frames[view] if row["fold"] == (held+1)%5]
            fit = study.reserve_fit(reserved,prior,index,offset,audit,budget)
            assert fit["support"]["passes"]
            fit.update(word_frequencies=[[word,count] for word,count in sorted(index.counts.items())],
                positive_frequency_cells=index.positive_count_cells,
                conditional_frequency_degrees=index.conditional_frequency_degrees,
                fitting_records_sha256=base.digest(fitting))
            fitted[held] = fit,index,offset
            old = archive["views"][view]["reuse_fits"][str(held)]
            reference_fits[str(held)] = dict(models=old["models"],support=old["support"],
                records_sha256=old["records_sha256"],reserve_trace_sha256=base.digest(old["trace"]))
            checkpoint(dict(stage="FREQUENCY_FIT_COMPLETE",view=view,fold=held))
        book = {}
        for gi,group in enumerate(sorted({row["group"] for row in frames[view]})):
            indices = [i for i,row in enumerate(frames[view]) if row["group"] == group]
            records = [frames[view][i] for i in indices]
            held = records[0]["fold"]
            prior,_,stock = components[held]
            fit,index,offset = fitted[held]
            info = archive["views"][view]["base_fits"][str(held)]
            assert group in info["held"] and group not in info["train"]+info["calibration"]
            book[group] = group_record(records,indices,archive["views"][view]["ledger"][group],
                prior,index,offset,fit["weights"],222200000+100000*vi+100*gi,
                out,view+"/"+group,audit,budget,checkpoint)
            checkpoint(dict(stage="FREQUENCY_GROUP_COMPLETE",view=view,group=group))
        views[view] = dict(frames=frames[view],base_fits=archive["views"][view]["base_fits"],
            calibration_fits=archive["views"][view]["calibration_fits"],
            frequency_fits={str(held):entry[0] for held,entry in fitted.items()},
            fixed_reference_fits=reference_fits,ledger=book,assessment=assess(book,vi,audit),
            original_reference_assessment=archive["views"][view]["assessment"])
    table_sha = sha256(gzip.compress(files.encode(tables),mtime=0)).hexdigest()
    assert table_sha == (previous.previous.previous.OWNED_TABLE_SHA if owned else
                         previous.previous.previous.TABLE_SHA)
    return dict(outcome=verdict(views),views=views,source_role="DERIVED_E2221_ALL_TRAIN_FRAMES",
        input_container_role=archive["source_role"],source_policy_counts=archive["source_policy_counts"],
        protected_access=False,raw_frames_preserved=True,original_MS_first_words_omitted=True,
        N_layout_K_and_individual_widths_supplied=True,original_table_reconstruction_sha256=table_sha,
        original_table_body_reads=0,original_generation_sidecar_body_reads=0,
        base_model_parameter_changes=0,offset_changes=0,fitting_vocabulary_additions=0,query_refits=0,
        shared_actual_prefix_class_probabilities=True,unfamiliar_forecasts_equal_BASE=True,
        frequency_query_updates=0,query_word_donor_cache=False,new_mixture_parameters=10,
        empirical_frequency_capacity_reported=True,fixed_reference_parameters_and_panels_preserved=True,
        new_reference_generation_or_source_sidecar_reads=0,
        word_frozen_page_rows=True,virtual_record_final_EOS_model_events=True,
        prior_scores_decoded_declared_reused=True),tables


def assess(book, view_index, audit=False):
    support = dict(records=sum(row["records"] for row in book.values()), groups=len(book),
        within_pair_groups=sum(row["observed"][3] > 0 for row in book.values()),
        adjacent_pair_groups=sum(row["observed"][6] > 0 for row in book.values()))
    support["passes"] = (min(support["groups"], support["within_pair_groups"],
                            support["adjacent_pair_groups"]) >= 20 and support["records"] >= 200)
    forecasts = {}
    for pi, panel in enumerate(("FULL", "UNFAMILIAR", "FAMILIAR")):
        cells = {group:row[panel] for group,row in book.items() if row[panel]["n"]}
        count = sum(row["n"] for row in cells.values())
        passes = len(cells) >= 20 and count >= 150
        tests = {}
        for ci, (name, plus, minus) in enumerate(CONTRASTS):
            values = {group:(row["sums"][plus]-row["sums"][minus])/row["n"]
                      for group,row in cells.items()}
            tests[name] = (base.estimate(values, 2222100+100000*view_index+100*pi+ci,
                                        .01 if panel == "FULL" else .02, audit)
                           if passes else dict(status="UNASSESSABLE"))
        forecasts[panel] = dict(n=count, groups=len(cells), passes=passes, tests=tests)
    actual = np.mean([base.rates(row["observed"]) for row in book.values()], axis=0)
    generation = {}
    for name in MODELS:
        draws = np.array([np.mean([base.rates(row["generation"][name][draw]["moments"])
                                   for row in book.values()], axis=0) for draw in range(19)])
        tests = {}
        for index, (metric, margin) in enumerate(zip(base.METRICS, base.MARGINS, strict=True)):
            mean = float(draws[:,index].mean())
            low, high = float(draws[:,index].min()), float(draws[:,index].max())
            tests[metric] = dict(actual=float(actual[index]), mean=mean, range=[low,high],
                margin=margin, supplied=index == 0,
                passes=bool(low <= actual[index] <= high and abs(mean-actual[index]) <= margin))
        generation[name] = dict(tests=tests,
            joint=all(tests[metric]["passes"] for metric in base.METRICS[1:]))
    return dict(support=support, forecasts=forecasts, generation=generation)


def run_once(path,expected,split,folds,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    assert not (ROOT/out/(phase+"_started.json")).exists()
    start,peak=time.monotonic(),0
    write(out+"/"+phase+"_started.json",dict(freeze_commit=freeze,owned=owned))
    write(out+"/"+phase+"_source_journal.json",dict(path=path,sha256=expected,
        role="OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2221_ALL_TRAIN_FRAMES"))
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
