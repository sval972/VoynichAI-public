"""Full-shape invented timing and frozen-reference checks for frequency production."""
from math import log
from pathlib import Path
import json
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import fitting_frequency as study
from tools import E2221 as reference

SOURCE = "results/E2221/owned/1795135442959876600/producer.json.gz"
SHA = "42175c5573767485798e9989d417b94b90ef7414a8976f0edcbef17e1e01e085"
LAYOUT = "results/E2221/owned/1795135442959876600/invented_layout.json"
OUT = "results/preparation/20261119_fitting_frequency"


def main():
    started = time.monotonic()
    peak = 0
    reference.write(OUT+"/benchmark_started.json",dict(source=SOURCE,sha256=SHA,
                    actual_payload_reads=0,protected_payload_reads=0))
    def budget():
        nonlocal peak
        peak = max(peak,reference.files.working_set())
        assert peak < 768*1024**2 and time.monotonic()-started < 900
    try:
        archive = reference.read_archive(SOURCE,SHA)
        layout = reference.load(LAYOUT)
        frames = study.projected(archive,layout["split"],layout["folds"],True)
        values = {}
        result = dict(source=SOURCE,sha256=SHA,actual_payload_reads=0,protected_payload_reads=0,
                      timings={},frequency_count_cells={})
        with (ROOT/OUT/"benchmark_progress.jsonl").open("xb") as stream:
            def checkpoint(row):
                stream.write(reference.files.encode(row))
                stream.flush()
                assert stream.tell() < 5*1024**2
                budget()
            for audit in (False,True):
                phase = "auditor" if audit else "producer"
                begin = time.monotonic()
                values[phase] = {}
                cohort_seconds = 0.
                for vi,view in enumerate(reference.VIEWS):
                    components,_ = reference.core.reconstruct(frames[view],audit)
                    fitted = {}
                    for held,(prior,_,stock) in components.items():
                        index = study.fitting_index(frames[view],held,prior.alphabet,audit)
                        assert index.stock == stock
                        offset = archive["views"][view]["calibration_fits"][str(held)]["offset"]
                        reserved = [row for row in frames[view] if row["fold"] == (held+1)%5]
                        fit = study.reserve_fit(reserved,prior,index,offset,audit,budget)
                        assert fit["support"]["passes"]
                        fitted[held] = index,offset,fit
                        result["frequency_count_cells"][phase+"_"+view+"_"+str(held)] = dict(
                            positive_cells=index.positive_count_cells,
                            conditional_degrees=index.conditional_frequency_degrees)
                        checkpoint(dict(phase=phase,stage="RESERVE_COMPLETE",view=view,fold=held))
                    for gi,group in enumerate(sorted({row["group"] for row in frames[view]})):
                        records = [row for row in frames[view] if row["group"] == group]
                        held = records[0]["fold"]
                        prior,_,stock = components[held]
                        index,offset,fit = fitted[held]
                        traced = study.trace(records,prior,index,offset,audit,budget)
                        saved = archive["views"][view]["ledger"][group]["words"]
                        assert len(traced) == len(saved)
                        for row,old in zip(traced,saved,strict=True):
                            assert (row["locus"],row["position"],row["unknown"]) == (
                                old["locus"],old["position"],old["unknown"])
                            assert abs(row["unknown_probability"]-old["unknown_probability"]) < 1e-9
                            assert abs(row["components"][0]/log(2)-old["scores"][0]) < 1e-8
                        before = time.monotonic()
                        generated = study.draw(records,prior,index,offset,fit["weights"],
                            222200000+100000*vi+100*gi,audit,budget)
                        cohort_seconds += time.monotonic()-before
                        values[phase][view,group] = dict(trace=traced,generated=generated)
                        checkpoint(dict(phase=phase,stage="GROUP_COMPLETE",view=view,group=group))
                elapsed = time.monotonic()-begin
                forecast = 1.5*(elapsed+18*cohort_seconds)+30
                result["timings"][phase] = dict(seconds=elapsed,one_cohort_seconds=cohort_seconds,
                                                conservative_full_seconds=forecast)
                checkpoint(dict(phase=phase,stage="PHASE_TIMING_COMPLETE",timing=result["timings"][phase]))
        maximum = [0.,""]
        for key,value in values["producer"].items():
            maximum = reference.base.compare(value,values["auditor"][key],str(key),maximum)
        result.update(status="ADMIT_COST" if max(row["conservative_full_seconds"]
            for row in result["timings"].values()) < 2400 else "PARK_COST",
            seconds=time.monotonic()-started,peak_bytes=peak,maximum_delta=maximum)
        reference.write(OUT+"/cost_forecast.json",result)
        print(json.dumps(result))
    except BaseException as error:
        reference.write(OUT+"/benchmark_original_failure.json",dict(type=type(error).__name__,
            error=str(error),traceback=traceback.format_exc(),seconds=time.monotonic()-started,
            peak_bytes=peak,actual_payload_reads=0,protected_payload_reads=0))
        raise


if __name__ == "__main__":
    main()
