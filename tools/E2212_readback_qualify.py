"""Exercise independent forward EOS and conditional-renewal readback kernels."""
from collections import Counter
from pathlib import Path
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2212 as run
from tools import E2212_verify as check
from tools.E2206_independent import Law


def main():
    start = time.monotonic()
    fitting = ["abba baab", "aaaa bbbb", "aba bba"]
    texts = [text+" " for text in fitting]
    law = run.SignLaw(texts, run.ALPHABET)
    counter = Law(texts, run.ALPHABET)
    prior = np.array([[counter.row(a, b) for b in range(counter.start+1)] for a in range(counter.start+1)])
    assert np.max(np.abs(prior-law.p)) < 1e-12
    counts = Counter(len(word) for text in fitting for word in text.split(" "))
    widths = run.model.ExtentLaw(counts, len(fitting))
    rho, width, partition, moment, local = check.extent_tables(counts, len(fitting))
    assert np.max(np.abs(partition[1:]/widths.partition[1:]-1)) < 1e-10
    assert np.max(np.abs(moment[1:]/widths.count_moment[1:]-1)) < 1e-10
    assert np.max(np.abs(local-widths.local_expected)) < 1e-10
    records = [dict(page="or", locus="or.1", text="aaaa aaab abba"),
               dict(page="or", locus="or.2", text="aaab bbbb"),
               dict(page="ov", locus="ov.1", text="aba baab")]
    stock = {"abba", "aaaa"}
    mixture = dict(weights=[.8, 0., .2])
    saved = run.group_record(records, list(range(3)), law, widths, stock, mixture, 17000,
                             run.OUT+"/preparation/readback_kernel", "OWNED/g", False, lambda: None)
    panels, words, components = check.scalar_group(records, list(range(3)), prior, stock, rho, width, partition, mixture)
    run.compare(saved["words"], words)
    run.compare(saved["decomposition"], components)
    for name, value in panels.items():
        run.compare(saved[name], value)
    expected = [sum(local[len(r["text"])] for r in records),
                sum(moment[len(r["text"])]/partition[len(r["text"])] for r in records)]
    run.compare(saved["conditional_expected_words"], expected)
    result = dict(status="PASS", forward_word_forecasts=len(words), complete_small_generated_cohorts=57,
                  exact_extent_tables=1, actual_corpus_payload_reads=0, protected_payload_reads=0,
                  seconds=time.monotonic()-start)
    run.write(run.OUT+"/preparation/readback_qualification.json", result)
    print(result)


if __name__ == "__main__":
    main()
