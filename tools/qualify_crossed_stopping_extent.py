"""Source-free crossed-law normalization, opposed truths and width coupling."""
from itertools import product
from math import exp, fsum, log
from pathlib import Path
from random import Random
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.qualify_stopped_extent_words import toy_law
from src.statistics import stopped_extent_words as model
from tools.E2194_span import SignLaw

OUT = ROOT/"results/preparation/20261119_crossed_stopping_extent"
MODES = ((False, False), (True, False), (False, True), (True, True))
NAMES = ("ERASED", "END_ONLY", "EXTENT_ONLY", "STOPPED")


def density(text, spelling, extent, audit=False):
    rows = model.WordRows(toy_law(), audit)
    widths = model.ExtentLaw({1: 3, 2: 4, 3: 2}, 3, 8)
    remaining = len(text)
    pieces = []
    for word in text.split(" "):
        erased, stopped = rows.probability_pair(word)
        pieces.append((stopped if spelling else erased) +
                      widths.log_probability(len(word), remaining, extent))
        remaining -= len(word)+(len(word) < remaining)
    assert remaining == 0
    return fsum(pieces)


def finite_checks():
    normalizations = 0
    records = 0
    comparison = None
    for extent in range(1, 8):
        texts = ["".join(chars) for chars in product("ab ", repeat=extent)
                 if chars[0] != " " and chars[-1] != " " and "  " not in "".join(chars)]
        probabilities = []
        for text in texts:
            scores = [density(text, spelling, width) for spelling, width in MODES]
            assert abs(scores[1]+scores[2]-scores[0]-scores[3]) < 1e-11
            probabilities.append([exp(score) for score in scores])
            records += 1
        totals = [fsum(row[i] for row in probabilities) for i in range(4)]
        assert max(abs(total-1) for total in totals) < 2e-11
        normalizations += 4
        if extent == 6:
            expected_words = [fsum(row[i]*len(text.split(" "))
                                  for row, text in zip(probabilities, texts, strict=True)) for i in range(4)]
            expected_unknown = [fsum(row[i]*sum(not word.endswith("a") for word in text.split(" "))
                                    for row, text in zip(probabilities, texts, strict=True)) for i in range(4)]
            rates = [u/n for u, n in zip(expected_unknown, expected_words, strict=True)]
            separation = abs(rates[1]-rates[2])
            assert separation > .04
            truth_errors = {}
            for name, actual in (("END_ONLY_TRUTH", rates[1]), ("EXTENT_ONLY_TRUTH", rates[2])):
                truth_errors[name] = abs(rates[2]-actual)-abs(rates[1]-actual)
            assert truth_errors["END_ONLY_TRUTH"] > .02
            assert truth_errors["EXTENT_ONLY_TRUTH"] < -.02
            middle = (rates[1]+rates[2])/2
            missing_errors = [abs(rates[i]-middle) for i in (1, 2)]
            assert abs(missing_errors[0]-missing_errors[1]) < 1e-12 and min(missing_errors) > .02
            kl_end = fsum(row[1]*log(row[1]/row[2])/log(2) for row in probabilities)
            kl_extent = fsum(row[2]*log(row[1]/row[2])/log(2) for row in probabilities)
            assert kl_end > .005 and kl_extent < -.005
            comparison = dict(unfamiliar_rates=dict(zip(NAMES, rates)),
                              expected_words=dict(zip(NAMES, expected_words)),
                              primary_error_truths=truth_errors,
                              missing_family_equal_errors=missing_errors,
                              complete_logscore_truths=[kl_end, kl_extent])
    # At N2 only one word is feasible. Constant EOS gives identical laws.
    for text in ("aa", "ab", "ba", "bb"):
        for audit in (False, True):
            rows = model.WordRows(toy_law(True), audit)
            erased, stopped = rows.probability_pair(text)
            assert abs(erased-stopped) < 1e-11
    return dict(normalizations=normalizations, record_factor_identities=records,
                opposed_truth=comparison, constant_EOS_single_word_ambiguity_cases=8)


def draw_widths(extents, spelling, extent, seed):
    rng = Random(seed)
    rows = model.WordRows(toy_law())
    widths = model.ExtentLaw({1: 3, 2: 4, 3: 2}, 3, 64)
    paths = []
    for size in extents:
        rows.reset_context()
        remaining = size
        path = []
        while remaining:
            length = widths.draw(remaining, extent, rng)
            rows.draw_word(length, spelling, rng)
            path.append(length)
            remaining -= length+(length < remaining)
        assert sum(path)+len(path)-1 == size
        paths.append(path)
    return paths


def coupling_checks():
    checks = 0
    for extent in (False, True):
        for seed in range(8):
            sizes = [1+i%32 for i in range(64)]
            erased = draw_widths(sizes, False, extent, seed)
            stopped = draw_widths(sizes, True, extent, seed)
            assert erased == stopped
            checks += len(sizes)
    return dict(exact_paired_record_width_vectors=checks, width_laws=2,
                random_choice_schedule="One width choice and one letter choice per generated position")


def resource_check():
    alphabet = tuple("abcdefghijklmnopqrstuvwxyz ")
    prior = SignLaw(["abcdefghijklmnopqrstuvwxyz abcdefghijklmnopqrstuvwxyz ",
                     "zyxwvutsrqponmlkjihgfedcba abcdefghijklmnopqrstuvwxyz "], alphabet)
    widths = model.ExtentLaw({3: 20, 4: 30, 5: 40, 6: 40, 7: 30, 8: 20}, 30)
    timings = {}
    for audit in (False, True):
        row = []
        for spelling, extent in ((True, False), (False, True)):
            learned = model.WordRows(prior, audit)
            rng = Random(2215000)
            start = time.monotonic()
            for index in range(2000):
                if index % 7 == 0:
                    learned.reset_context()
                widths.draw(64, extent, rng)
                word = learned.draw_word(3+index%6, spelling, rng)
                assert len(word) == 3+index%6
            row.append(time.monotonic()-start)
        timings["auditor" if audit else "producer"] = row
    forecast = max(sum(row) for row in timings.values())/2000*17676*19
    return dict(two_crossed_model_2000_word_seconds=timings,
                forecast_seconds=forecast, safety_factor=1.75,
                forecast_with_factor=1.75*forecast,
                admitted=1.75*forecast < 900,
                caveat="Synthetic widths3..8 cost sample, full original invented pipeline still required")


def main():
    OUT.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    (OUT/"started.json").write_text(json.dumps(dict(actual_payload_reads=0, protected_payload_reads=0))+"\n")
    try:
        finite = finite_checks()
        coupling = coupling_checks()
        resource = resource_check()
        result = dict(status="PASS", finite=finite, coupling=coupling, resource=resource,
                      actual_payload_reads=0, protected_payload_reads=0, seconds=time.monotonic()-start)
        (OUT/"qualification.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
        print(json.dumps(result))
    except BaseException as error:
        import traceback
        (OUT/"original_failure.json").write_text(json.dumps(dict(
            type=type(error).__name__, error=str(error), traceback=traceback.format_exc()), indent=2)+"\n")
        raise


if __name__ == "__main__":
    main()
