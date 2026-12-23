"""Full-shape invented-data timing before any new manuscript admission."""
from pathlib import Path
import json
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2220 as reference
from tools import shared_vocabulary_reuse as study

SOURCE = "results/E2220/owned/1795130556477649200/producer.json.gz"
SHA = "727e0b63913a113b03a7d3c89fbb17272bcfb0573fd2e51951bbd34f13b4373f"
LAYOUT = "results/E2220/owned/1795130556477649200/invented_layout.json"
OUT = "results/preparation/20261119_shared_vocabulary_reuse"


def main():
    started = time.monotonic()
    peak = 0
    reference.write(OUT+"/benchmark_started.json", dict(source=SOURCE, sha256=SHA,
                    actual_payload_reads=0, protected_payload_reads=0))
    def budget():
        nonlocal peak
        peak = max(peak, reference.files.working_set())
        assert peak < 768*1024**2 and time.monotonic()-started < 1800
    try:
        archive = reference.read_archive(SOURCE, SHA)
        layout = reference.load(LAYOUT)
        frames = study.projected(archive, layout["split"], layout["folds"], True)
        values = {}
        result = dict(source=SOURCE, sha256=SHA, actual_payload_reads=0,
                      protected_payload_reads=0, timings={})
        with (ROOT/OUT/"benchmark_progress.jsonl").open("xb") as stream:
            def checkpoint(row):
                stream.write(reference.files.encode(row))
                stream.flush()
                budget()
            for audit in (False, True):
                phase = "auditor" if audit else "producer"
                before = time.monotonic()
                fits = {}
                values[phase] = {}
                generation_seconds = 0.
                for vi, view in enumerate(reference.VIEWS):
                    components, _ = reference.core.reconstruct(frames[view], audit)
                    for held, (prior, _, stock) in components.items():
                        compiled = study.fresh_model.compile_stock(stock, prior.alphabet)
                        index = study.model.MutationIndex(stock, prior.alphabet, audit)
                        offset = archive["views"][view]["calibration_fits"][str(held)]["offset"]
                        reserved = [row for row in frames[view] if row["fold"] == (held+1)%5]
                        fitted = study.reserve_fit(reserved, prior, stock, compiled, index,
                                                   offset, audit, budget)
                        fits[view, held] = fitted, compiled, index, offset
                        checkpoint(dict(phase=phase, stage="RESERVE_COMPLETE", view=view, fold=held))
                    for gi, group in enumerate(sorted({row["group"] for row in frames[view]})):
                        records = [row for row in frames[view] if row["group"] == group]
                        held = records[0]["fold"]
                        prior, _, stock = components[held]
                        fitted, compiled, index, offset = fits[view, held]
                        traced = study.trace(records, prior, stock, compiled, index, offset, audit, budget)
                        values[phase][view, group] = dict(trace=traced, draws={})
                        for mi, name in enumerate(study.MODELS):
                            begin = time.monotonic()
                            generated = study.draw(records, prior, stock, compiled, index, offset,
                                fitted["models"][name]["weights"],
                                222100000+100000*vi+1000*gi+100*mi, audit, budget)
                            generation_seconds += time.monotonic()-begin
                            values[phase][view, group]["draws"][name] = generated
                        checkpoint(dict(phase=phase, stage="GROUP_COMPLETE", view=view, group=group))
                elapsed = time.monotonic()-before
                forecast = 1.5*(elapsed+18*generation_seconds)+30
                result["timings"][phase] = dict(seconds=elapsed,
                    all_three_one_cohort_seconds=generation_seconds,
                    conservative_full_seconds=forecast)
                checkpoint(dict(phase=phase, stage="PHASE_TIMING_COMPLETE",
                                timing=result["timings"][phase]))
        maximum = [0., ""]
        for key, value in values["producer"].items():
            maximum = reference.base.compare(value, values["auditor"][key], str(key), maximum)
        result.update(status="ADMIT_COST" if max(row["conservative_full_seconds"]
                         for row in result["timings"].values()) < 2400 else "PARK_COST",
                      maximum_delta=maximum, peak_bytes=peak, seconds=time.monotonic()-started)
        reference.write(OUT+"/cost_forecast.json", result)
        print(json.dumps(result))
    except BaseException as error:
        reference.write(OUT+"/benchmark_original_failure.json", dict(type=type(error).__name__,
            error=str(error), traceback=traceback.format_exc(), seconds=time.monotonic()-started,
            peak_bytes=peak, actual_payload_reads=0, protected_payload_reads=0))
        raise


if __name__ == "__main__":
    main()
