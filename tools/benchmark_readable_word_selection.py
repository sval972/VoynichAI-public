"""Bounded full-fold invented cost for normalized readable word selection."""
from math import log
from pathlib import Path
import json
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import readable_word_selection as study

SOURCE = "results/E2219/owned/1795123546344256900/producer.json.gz"
SHA = "6b873f7dfa574ddeb6c94a1fe6cae1f5697567af148525284ccd747aacc94b92"
OUT = "results/preparation/20261120_readable_word_selection"


def main():
    started, peak = time.monotonic(), 0
    reference = study.reference
    reference.write(OUT+"/benchmark_started.json", dict(source=SOURCE, sha256=SHA,
                    actual_payload_reads=0, protected_payload_reads=0))
    def budget():
        nonlocal peak
        peak = max(peak, reference.files.working_set())
        assert peak < 768*1024**2 and time.monotonic()-started < 1800
    try:
        archive = reference.read_archive(SOURCE, SHA)
        frames, alphabet = study.projected(archive, True)
        values, timings = {}, {}
        words = reserve_words = 0
        with (ROOT/OUT/"benchmark_progress.jsonl").open("xb") as stream:
            def checkpoint(row):
                stream.write(reference.files.encode(row))
                stream.flush()
                assert stream.tell() < 1024**2
                budget()
            for audit in (False, True):
                phase = "auditor" if audit else "producer"
                begin = time.monotonic()
                values[phase] = {}
                for fi, form in enumerate(study.FORMS):
                    prior, stock, info = reference.study.fitting(frames, alphabet, 0, fi, audit)
                    assert info == archive["fits"]["0"][form]
                    index = study.fitting_index(frames, alphabet, 0, fi, audit)
                    assert index.stock == stock
                    mutation = study.reuse.MutationIndex(stock, alphabet, audit)
                    fit = study.reserve_fit(frames, 0, fi, prior, index, mutation, audit, budget)
                    assert fit["support"]["passes"]
                    values[phase][form, "FIT"] = fit
                    reserve_words += fit["support"]["words"] if not audit else 0
                    checkpoint(dict(phase=phase, stage="RESERVE_FIT_COMPLETE", form=form,
                                    words=fit["support"]["words"]))
                    for page in info["held"]:
                        traced = study.page_trace(frames[page], fi, prior, index, mutation, audit, budget=budget)
                        old = archive["ledger"][page]["forms"][form]["events"]
                        for event, saved in zip(traced, old, strict=True):
                            assert [event["order"], event["position"], event["unknown"]] == saved[:3]
                            reference.compare(event["unknown_probability"], saved[3])
                            reference.compare(event["components"][0]/log(2), saved[4])
                        scores = [study.scores(event, fit["models"]) for event in traced]
                        values[phase][form, page] = dict(trace=traced, scores=scores)
                        words += len(traced) if not audit else 0
                        checkpoint(dict(phase=phase, stage="PAGE_COMPLETE", form=form, page=page))
                elapsed = time.monotonic()-begin
                timings[phase] = dict(one_fold_seconds=elapsed, conservative_full_seconds=1.5*5*elapsed+30)
                checkpoint(dict(phase=phase, stage="PHASE_COMPLETE", timing=timings[phase]))
        maximum = [0., ""]
        for key, value in values["producer"].items():
            maximum = reference.compare(value, values["auditor"][key], str(key), maximum)
        proof = dict(status="ADMIT_COST" if max(row["conservative_full_seconds"] for row in timings.values()) < 3600
                     else "PARK_COST", source=SOURCE, sha256=SHA, alphabet_size=len(alphabet),
            timings=timings, seconds=time.monotonic()-started, peak_working_set_bytes=peak,
            query_words_one_fold=words, reserve_words_one_fold=reserve_words,
            maximum_delta=maximum, original_FRESH_scores_and_mass_identity=True,
            original_actual_input_table_generation_body_reads=0,
            actual_payload_reads=0, protected_payload_reads=0)
        reference.write(OUT+"/cost_forecast.json", proof)
        print(json.dumps(proof))
    except BaseException as error:
        reference.write(OUT+"/benchmark_original_failure.json", dict(type=type(error).__name__,
            error=str(error), traceback=traceback.format_exc(), seconds=time.monotonic()-started,
            peak_working_set_bytes=peak, actual_payload_reads=0, protected_payload_reads=0))
        raise


if __name__ == "__main__":
    main()
