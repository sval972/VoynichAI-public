"""Full-shape invented feasibility for three complete-N class/width mechanisms."""
from math import isfinite
from pathlib import Path
import gzip
import json
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import coupled_extent_study as study
from tools import E2222 as reference

SOURCE = "results/E2222/owned/1795143567377267300/producer.json.gz"
SHA = "cc40c7402bb983065fd654b3fdbaf85bd486e2f4a2add33909357ad50fc1e28c"
LAYOUT = "results/E2222/owned/1795143567377267300/invented_layout.json"
OUT = "results/preparation/20261119_coupled_extent"


def main():
    started = time.monotonic()
    peak = 0
    reference.write(OUT+"/benchmark_started.json",dict(source=SOURCE,sha256=SHA,
                    actual_payload_reads=0,protected_payload_reads=0))
    def budget():
        nonlocal peak
        peak = max(peak,reference.files.working_set())
        assert peak < 768*1024**2 and time.monotonic()-started < 3600
    try:
        archive = reference.read_archive(SOURCE,SHA)
        layout = reference.load(LAYOUT)
        frames = study.projected(archive,layout["split"],layout["folds"],True)
        result = dict(source=SOURCE,sha256=SHA,actual_payload_reads=0,protected_payload_reads=0,
                      timings={},offsets={},new_full_N_models=list(study.model.MODELS))
        values = {}
        with (ROOT/OUT/"benchmark_progress.jsonl").open("xb") as stream:
            def checkpoint(row):
                stream.write(reference.files.encode(row))
                stream.flush()
                assert stream.tell() < 5*1024**2
                budget()
            for audit in (False,True):
                phase = "auditor" if audit else "producer"
                begin = time.monotonic()
                fitted = {}
                values[phase] = {}
                cohort_seconds = 0.
                tables = {}
                for vi,view in enumerate(reference.VIEWS):
                    components,tables[view] = reference.core.reconstruct(frames[view],audit)
                    for held,(prior,widths,stock) in components.items():
                        compiled = study.model.fixed.compile_stock(stock,prior.alphabet)
                        conditional = archive["views"][view]["calibration_fits"][str(held)]
                        assert conditional["status"] == "FINITE_OFFSET" and conditional["support"]["passes"]
                        reserved = [row for row in frames[view] if row["fold"] == (held+1)%5]
                        fit = study.reserve_offset(reserved,prior,widths,stock,compiled,audit,budget)
                        assert fit["status"] == "FINITE_OFFSET" and fit["support"]["passes"]
                        check = fit["conditional_offset_identity_check"]
                        assert check["status"] == "FINITE_OFFSET"
                        assert abs(check["offset"]-conditional["offset"]) < 1e-8
                        fitted[view,held] = fit,compiled,conditional["offset"]
                        values[phase][view,"FIT",held] = fit
                        result["offsets"][phase+"_"+view+"_"+str(held)] = dict(
                            joint=fit["offset"],conditional=conditional["offset"],support=fit["support"])
                        checkpoint(dict(phase=phase,stage="GLOBAL_OFFSET_COMPLETE",view=view,fold=held))
                    for gi,group in enumerate(sorted({row["group"] for row in frames[view]})):
                        records = [row for row in frames[view] if row["group"] == group]
                        held = records[0]["fold"]
                        prior,widths,stock = components[held]
                        fit,compiled,conditional = fitted[view,held]
                        traced = study.trace(records,prior,widths,stock,compiled,
                                             fit["offset"],conditional,audit,budget)
                        old = archive["views"][view]["ledger"][group]["words"]
                        assert len(traced) == len(old)
                        for row,saved in zip(traced,old,strict=True):
                            assert (row["locus"],row["position"],row["unknown"]) == (
                                saved["locus"],saved["position"],saved["unknown"])
                            assert abs(row["conditional_spelling_bits"]-saved["scores"][0]) < 1e-8
                            assert all(isfinite(value) for value in row["scores"])
                        draws = {}
                        for mi,kind in enumerate(study.model.MODELS):
                            offset = fit["offset"] if kind == "JOINT" else conditional
                            before = time.monotonic()
                            sampled = study.draw(records,prior,widths,stock,compiled,kind,offset,
                                222300000+1000000*vi+10000*gi+100*mi,audit,budget)
                            cohort_seconds += time.monotonic()-before
                            draws[kind] = sampled
                        values[phase][view,"GROUP",group] = dict(trace=traced,draws=draws)
                        checkpoint(dict(phase=phase,stage="GROUP_COMPLETE",view=view,group=group))
                table_sha = reference.sha256(gzip.compress(reference.files.encode(tables),mtime=0)).hexdigest()
                assert table_sha == reference.previous.previous.previous.OWNED_TABLE_SHA
                elapsed = time.monotonic()-begin
                forecast = 1.5*(elapsed+18*cohort_seconds)+30
                result["timings"][phase] = dict(seconds=elapsed,one_cohort_three_models_seconds=cohort_seconds,
                                                conservative_full_seconds=forecast)
                checkpoint(dict(phase=phase,stage="PHASE_TIMING_COMPLETE",timing=result["timings"][phase]))
        maximum = [0.,""]
        for key,value in values["producer"].items():
            maximum = reference.base.compare(value,values["auditor"][key],str(key),maximum)
        result.update(status="ADMIT_COST" if max(row["conservative_full_seconds"]
            for row in result["timings"].values()) < 7200 else "PARK_COST",
            seconds=time.monotonic()-started,peak_bytes=peak,maximum_delta=maximum,
            original_table_body_reads=0,old_actual_width_component_identity=True)
        reference.write(OUT+"/cost_forecast.json",result)
        print(json.dumps(result))
    except BaseException as error:
        reference.write(OUT+"/benchmark_original_failure.json",dict(type=type(error).__name__,
            error=str(error),traceback=traceback.format_exc(),seconds=time.monotonic()-started,
            peak_bytes=peak,actual_payload_reads=0,protected_payload_reads=0))
        raise


if __name__ == "__main__":
    main()
