"""Full-shape invented-data timing and transport-implementation equivalence probe."""
from hashlib import sha256
from pathlib import Path
import gzip
import json
import sys
import time
import traceback

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import vocabulary_calibration as study
from tools.E2211 import compare
from tools import E2218 as reference

SOURCE="results/E2218/owned/1795117253143667900/producer.json.gz"
SHA="b09dc64f8b90f723e90fc5e8b06de7ef6a9a5cea27411f79e35307e9be383215"
LAYOUT="results/E2218/owned/1795117253143667900/invented_layout.json"
OUT="results/preparation/20261119_vocabulary_calibration"


def main():
    started=time.monotonic()
    target=ROOT/OUT
    target.mkdir(parents=True,exist_ok=True)
    assert not (target/"cost_forecast.json").exists()
    reference.write(OUT+"/benchmark_started.json",dict(source=SOURCE,sha256=SHA,
        actual_payload_reads=0,protected_payload_reads=0))
    peak=0

    def budget():
        nonlocal peak
        peak=max(peak,reference.files.working_set())
        assert peak<768*1024**2 and time.monotonic()-started<900

    try:
        archive=reference.read_archive(SOURCE,SHA)
        layout=reference.load(LAYOUT)
        frames=study.projected(archive,layout["split"],layout["folds"],True)
        values={}
        result=dict(source=SOURCE,sha256=SHA,actual_payload_reads=0,protected_payload_reads=0,
                    actual_word_events=17676,timings={},offset_summaries={})
        with (target/"benchmark_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(reference.files.encode(row))
                progress.flush()
                budget()
            for audit in (False,True):
                phase="auditor" if audit else "producer"
                begin=time.monotonic()
                tables={}
                values[phase]={}
                cohort_seconds=trace_seconds=fit_seconds=0.
                for vi,view in enumerate(reference.VIEWS):
                    components,tables[view]=reference.core.reconstruct(frames[view],audit)
                    offsets={}
                    for held,(prior,_,stock) in components.items():
                        compile_start=time.monotonic()
                        compiled=study.model.compile_stock(stock,prior.alphabet)
                        reserved=[row for row in frames[view] if row["fold"]==(held+1)%5]
                        fitted=study.reserve_offset(reserved,prior,stock,compiled,audit,budget)
                        assert fitted["status"]=="FINITE_OFFSET" and fitted["support"]["passes"],(view,held,fitted["status"],fitted["support"])
                        offsets[held]=(fitted,compiled)
                        fit_seconds+=time.monotonic()-compile_start
                        checkpoint(dict(phase=phase,stage="RESERVE_OFFSET_COMPLETE",view=view,fold=held,offset=fitted["offset"]))
                    result["offset_summaries"][phase+"_"+view]={
                        str(held):dict(offset=entry[0]["offset"],support=entry[0]["support"])
                        for held,entry in offsets.items()}
                    for gi,group in enumerate(sorted({row["group"] for row in frames[view]})):
                        records=[row for row in frames[view] if row["group"]==group]
                        held=records[0]["fold"]
                        prior,_,stock=components[held]
                        fitted,compiled=offsets[held]
                        before=time.monotonic()
                        observed=study.trace(records,prior,stock,compiled,fitted["offset"],audit,budget)
                        trace_seconds+=time.monotonic()-before
                        before=time.monotonic()
                        generated=study.draw(records,prior,stock,compiled,fitted["offset"],
                                             222000000+100000*vi+100*gi,audit,budget)
                        cohort_seconds+=time.monotonic()-before
                        values[phase][view,group]=dict(observed=observed,generated=generated)
                        checkpoint(dict(phase=phase,stage="FULL_GROUP_PROBE_COMPLETE",view=view,group=group,
                            fallback=generated["positive_complement_fallbacks"]))
                table_sha=sha256(gzip.compress(reference.files.encode(tables),mtime=0)).hexdigest()
                assert table_sha==reference.OWNED_TABLE_SHA
                elapsed=time.monotonic()-begin
                forecast=1.5*(elapsed+18*cohort_seconds)+30
                result["timings"][phase]=dict(seconds=elapsed,fit_seconds=fit_seconds,
                    trace_seconds=trace_seconds,one_cohort_seconds=cohort_seconds,
                    conservative_full_seconds=forecast)
        maximum=[0.,""]
        for key,left in values["producer"].items():
            maximum=compare(left,values["auditor"][key],str(key),maximum)
        result.update(maximum_delta=maximum,peak_bytes=peak,seconds=time.monotonic()-started,
            status="ADMIT_COST" if max(row["conservative_full_seconds"]
                   for row in result["timings"].values())<2400 else "PARK_COST")
        reference.write(OUT+"/cost_forecast.json",result)
        print(result)
    except BaseException as error:
        reference.write(OUT+"/benchmark_original_failure.json",dict(type=type(error).__name__,
            error=str(error),traceback=traceback.format_exc(),seconds=time.monotonic()-started,
            peak_bytes=peak,actual_payload_reads=0,protected_payload_reads=0))
        raise


if __name__=="__main__":
    main()
