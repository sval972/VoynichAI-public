"""Bounded invented historical calibration and generation cost measurement."""
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2229 as run


def main():
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    out = "results/preparation/20261120_readable_hurdle/benchmark_fast_" + phase
    started, peak = time.monotonic(), 0
    run.write(out + "_started.json", dict(actual_source_admissions=0, invented_only=True))
    def budget():
        nonlocal peak
        peak = max(peak, run.files.working_set())
        assert peak < 768*1024**2 and time.monotonic()-started < 1500
    try:
        metadata, tables = [run.read_archive(path, digest, 64*1024**2)
                            for path, digest in run.OWNED_SOURCE.items()]
        archive, frames, alphabet = run.study.projected(metadata, tables, True)
        selected = run.study.selected_pages(frames)
        measurement = {}
        for fi, form in enumerate(run.study.FORMS):
            prior, stock, info = run.study.readable.fitting(frames, alphabet, 0, fi, audit)
            assert info == archive["fits"][form]["0"]
            assert run.files.encode(prior.table) == run.files.encode(tables["readable"][form]["0"])
            fit = dict(prior=prior, stock=frozenset(stock),
                       compiled=run.study.compile_stock(stock, alphabet),
                       light_index=run.study.MutationIndex(stock, alphabet, audit),
                       vocabulary_offset=0., substitution_weights=(.5, .25, .25))
            reserve_pages = [p for p, rows in frames.items() if rows[0]["fold"] == 1]
            reserved = run.study.records_for(frames, reserve_pages, fi)
            before = time.monotonic()
            fitted = run.study.reserve(reserved, fit, audit, budget)
            reserve_seconds = time.monotonic()-before
            assert fitted["support"]["passes"] and fitted["vocabulary"]["status"] == "FINITE_OFFSET"
            offsets = [fitted["classes"][str(c)]["offset"] for c in (0, 1)]
            fit["vocabulary_offset"] = fitted["vocabulary"]["offset"]
            page = next(p for p in selected if frames[p][0]["fold"] == 0)
            records = run.study.records_for(frames, [page], fi)
            n = sum(len(row["text"].split(" ")) for row in records)
            before = time.monotonic()
            words = run.study.forecast(records, fit, offsets, audit, budget)
            forecast_seconds = time.monotonic()-before
            assert len(words) == n
            generation = {}
            for mi, model in enumerate(run.study.MODELS):
                before = time.monotonic()
                draws = []
                for draw in range(2):
                    generated = run.study.draw(records, fit, offsets,
                        model, 629000+100*mi+draw, audit, budget)
                    draws.append(dict(sha256=run.study.reference.study.reference.base.digest(generated["texts"]),
                        moments=run.study.reference.study.reference.base.moments(records,generated["texts"],stock,audit)))
                generation[model] = dict(seconds=time.monotonic()-before, words=2*n, draws=draws)
            total_selected = sum(len(row["words"]) for p in selected for row in frames[p])
            measurement[form] = dict(reserve_seconds=reserve_seconds, reserve_words=fitted["support"]["words"],
                selected_total_words=total_selected, forecast_seconds=forecast_seconds, forecast_words=n,
                vocabulary_fit=fitted["vocabulary"], return_fits=fitted["classes"], generation=generation)
            budget()
        expected = sum(row["reserve_seconds"]*46176/row["reserve_words"] +
                       row["forecast_seconds"]*row["selected_total_words"]/row["forecast_words"] +
                       sum(gen["seconds"]*19*row["selected_total_words"]/gen["words"]
                           for gen in row["generation"].values()) for row in measurement.values())
        result = dict(status="PASS" if 1.5*expected < run.HARD_SECONDS else "COST_PARK",
                      seconds=time.monotonic()-started, peak_working_set_bytes=peak,
                      conservative_phase_seconds=1.5*expected, measurement=measurement,
                      actual_source_admissions=0, invented_only=True)
        run.write(out+".json", result)
        print(json.dumps({k:v for k,v in result.items() if k != "measurement"}))
    except BaseException as error:
        import traceback
        run.write(out+"_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
            traceback=traceback.format_exc(),actual_source_admissions=0))
        raise


if __name__ == "__main__":
    main()
