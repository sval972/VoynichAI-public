"""Bounded owned-input delivery and cost check before a complete rehearsal."""
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import return_hurdle_study as study
from tools import E2227 as files
from tools.E2226_verify import quantile


def main():
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    destination = "results/preparation/20261120_return_hurdle/benchmark_" + phase
    started, peak = time.monotonic(), 0
    files.write(destination + "_started.json", dict(actual_native_admissions=0, actual_protected_admissions=0))
    def budget():
        nonlocal peak
        peak = max(peak, files.files.working_set())
        assert peak < 768*1024**2 and time.monotonic()-started < 600
    try:
        metadata, tables = [files.read_archive(path, digest, 64*1024**2)
                            for path, digest in files.OWNED_TRAIN.items()]
        layout = files.load(files.LAYOUT)
        frames, fits, packet = study.projected(
            metadata, tables, layout["split"], layout["folds"], audit, True)
        measured = {}
        for view in study.VIEWS:
            records = frames[view]
            fit = fits[view][0]
            reserve = [row for row in records if row["fold"] == 1]
            before = time.monotonic()
            fitted = study.reserve_fit(reserve, fit, audit, budget)
            reserve_seconds = time.monotonic()-before
            assert fitted["support"]["passes"]
            offsets = [fitted["classes"][str(unknown)]["offset"] for unknown in (0, 1)]
            assert all(row["status"] == "FINITE_OFFSET" for row in fitted["classes"].values())
            index = study.MutationIndex(fit["stock"], study.parameters.ALPHABET, audit)
            groups = sorted({row["group"] for row in records if row["fold"] == 0})[:2]
            book = {}
            for group in groups:
                subset = [row for row in records if row["group"] == group]
                n = sum(len(row["text"].split(" ")) for row in subset)
                before = time.monotonic()
                words = study.forecast(subset, fit, offsets, index, audit, budget)
                forecast_seconds = time.monotonic()-before
                assert len(words) == n
                assert sum(row["FULL"]["n"] for row in [study.score_panels(words)]) == n
                observed = study.reference.base.moments(subset, [row["text"] for row in subset], fit["stock"], audit)
                generation = {}
                for model_index, model in enumerate(study.GENERATORS):
                    before = time.monotonic()
                    draws = []
                    for draw_index in range(2):
                        generated = study.draw(subset, fit, offsets, index, model,
                                               612000+100*model_index+draw_index, audit, budget)
                        moments = study.reference.base.moments(subset, generated["texts"], fit["stock"], audit)
                        assert [moments[i] for i in (0, 1, 3, 6)] == [observed[i] for i in (0, 1, 3, 6)]
                        assert moments[2] == generated["generated_unfamiliar"]
                        draws.append(dict(moments=moments, sha256=study.reference.base.digest(generated["texts"])))
                    generation[model] = dict(seconds=time.monotonic()-before, words=2*n, draws=draws)
                book[group] = dict(words=n, records=len(subset), forecast_seconds=forecast_seconds,
                                   panels=study.score_panels(words), generation=generation)
                budget()
            measured[view] = dict(reserve_seconds=reserve_seconds, reserve_fit=fitted,
                                  total_words=sum(len(row["text"].split(" ")) for row in records), groups=book)
            study.MutationIndex.profile.cache_clear()
        forecast = reserve = generation = 0.
        for row in measured.values():
            reserve += row["reserve_seconds"] * row["total_words"] / row["reserve_fit"]["support"]["words"]
            forecast += max(group["forecast_seconds"]/group["words"] for group in row["groups"].values()) * row["total_words"]
            for model in study.GENERATORS:
                generation += max(group["generation"][model]["seconds"]/group["generation"][model]["words"]
                                  for group in row["groups"].values()) * 19 * row["total_words"]
        result = dict(status="PASS", audit=audit, actual_native_admissions=0, actual_protected_admissions=0,
                      seconds=time.monotonic()-started, peak_working_set_bytes=peak,
                      measured=measured, native_forecast_seconds=forecast, native_reserve_seconds=reserve,
                      native_generation_seconds=generation,
                      conservative_phase_forecast_seconds=1.5*(forecast+reserve+generation))
        files.write(destination + ".json", result)
        print(json.dumps({key:value for key,value in result.items() if key != "measured"}))
    except BaseException as error:
        import traceback
        files.write(destination + "_original_failure.json", dict(
            error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc(),
            actual_native_admissions=0, actual_protected_admissions=0))
        raise


if __name__ == "__main__":
    main()
