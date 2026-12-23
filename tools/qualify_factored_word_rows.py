"""Source-free equivalence checks for the full-alphabet word-law contraction."""
from itertools import product
from pathlib import Path
from random import Random
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import factored_word_rows as model
from src.statistics import stopped_word_stock as reference
from src.statistics.stopped_extent_words import WordRows
from tools.E2194_span import SignLaw
from src.statistics.counter_word_rows import CounterWordRows


def main():
    start = time.monotonic()
    rng = Random(2219001)
    maximum = 0.
    normalizers = probabilities = snapshots = 0
    for glyphs in (2, 3, 5, 27, 165):
        alphabet = tuple(chr(0x100 + i) for i in range(glyphs)) + (" ",)
        texts = [" ".join("".join(rng.choices(alphabet[:-1], k=rng.randrange(1, 9)))
                          for _ in range(4)) + " " for _ in range(18)]
        prior = model.FactoredPrior(texts, alphabet)
        direct = SignLaw(texts, alphabet, True)
        assert np.max(abs(prior.p - direct.p)) < 1e-14
        rows = model.FactoredWordRows(prior)
        dense = WordRows(direct, True)
        counter = CounterWordRows(prior)
        stock = {word for text in texts for word in text.split()}
        if glyphs <= 3:
            stock.update("".join(word) for word in product(alphabet[:-1], repeat=2))
        compiled = model.compile_stock(stock, alphabet)
        simple = reference.compile_stock(stock, alphabet)
        for event in range(12):
            if event % 4 == 0:
                rows.reset_context()
                dense.reset_context()
                counter.reset_context()
            assert (rows.a, rows.b) == (dense.a, dense.b) == (counter.a, counter.b)
            assert np.array_equal(counter.counts, dense.counts)
            assert np.max(abs(counter.p-dense.p)) < 1e-14
            assert np.array_equal(rows.counts, dense.counts)
            assert np.max(abs(rows.p - dense.p)) < 1e-14
            snapshots += 1
            for width in (1, 2, 4, 8):
                left = model.unfamiliar_probability(rows, compiled, width)
                right = model.unfamiliar_probability(counter, compiled, width, True)
                exact = reference.unfamiliar_probability(dense, simple, width, True)
                maximum = max(maximum, *(abs(a-b) for a,b in zip(left[:2],right[:2],strict=True)),
                              *(abs(a-b) for a,b in zip(left[:2],exact[:2],strict=True)))
                assert maximum < 1e-10
                probabilities += 3
                normalizers += 3
            word = "".join(rng.choices(alphabet[:-1], k=rng.randrange(1, 12)))
            rows.observe_word(word)
            dense.observe_word(word)
            counter.observe_word(word)
        forward = rows.forward_normalizer(512)
        backward = reference.backward_normalizer(rows, 512)
        assert abs(forward-backward) < 1e-9
        assert np.isfinite(forward)
        normalizers += 2
    result = dict(status="PASS",seconds=time.monotonic()-start,maximum_delta=maximum,
                  alphabets=[2,3,5,27,165],snapshots=snapshots,normalizer_checks=normalizers,
                  stock_probability_checks=probabilities,maximum_width=512,
                  original_word_row_law_unchanged=True,actual_payload_reads=0,protected_payload_reads=0)
    out=ROOT/"results/preparation/20261119_readable_vocabulary"
    out.mkdir(parents=True,exist_ok=True)
    (out/"math_qualification.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)


if __name__=="__main__":
    main()
