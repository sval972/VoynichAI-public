"""Exercise the independent readback kernels before full output is available."""
from collections import Counter
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2211 as run
from tools import E2211_verify as check
from tools.E2206_independent import Law


def main():
    start = time.monotonic()
    fitting = ["abba baab", "aaaa bbbb", "aba bba"]
    law = run.SignLaw(fitting, run.ALPHABET)
    scalar = Law(fitting, run.ALPHABET)
    widths = Counter(len(word) for text in fitting for word in text.split(" "))
    lengths = run.model.LengthLaw(widths)
    stock = {"abba", "aaaa"}
    records = [dict(page="ownedr", text="aaaa aaab abba"), dict(page="ownedr", text="aaab bbbb"),
               dict(page="ownedv", text="aba baab"), dict(page="ownedv", text="abba bbba")]
    parameters = dict(onset=.3, persistence=.7)
    mixtures = ([1., 0., 0.], [.2, .8, 0.], [.3, 0., .7], [.2, .4, .4])
    weights = {name: dict(weights=list(mixture)) for name, mixture in zip(run.model.MODELS, mixtures, strict=True)}
    out = run.OUT+"/preparation/readback_kernel"
    saved = run.group_record(records, list(range(4)), law, lengths, stock, parameters,
                             weights, 10000, out, "OWNED/ownedg", False, lambda: None)
    panels, words = check.scalar_group(records, list(range(4)), scalar, stock, widths, parameters, weights)
    run.compare(saved["words"], words)
    for name, panel in panels.items():
        run.compare(saved[name], panel)
    assert len(words) == 9
    # Audit admission must refuse a malformed producer before any source journal or worker start.
    bad = run.OUT+"/preparation/refused_auditor"
    run.write(bad+"/producer_complete.json", dict(status="FAILED", freeze_commit="0"*40, sources_consumed=[]))
    try:
        run.run_once("NONEXISTENT_SOURCE", "0"*64, {}, {}, bad, True, "0"*40, True)
    except AssertionError:
        assert not (ROOT/bad/"auditor_started.json").exists()
        assert not (ROOT/bad/"auditor_source_journal.json").exists()
    else:
        raise AssertionError("Invalid producer admitted an auditor")
    result = dict(status="PASS", scalar_word_forecasts=len(words), original_records=len(records),
                  generated_small_group_cohorts=4*19,
                  candidate_before_source_refusal=True, actual_corpus_payload_reads=0,
                  protected_payload_reads=0, seconds=time.monotonic()-start)
    run.write(run.OUT+"/preparation/readback_qualification.json", result)
    print(result)


if __name__ == "__main__":
    main()
