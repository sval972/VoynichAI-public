"""Source-free normalization, class sampling and reserve-offset identification."""
from itertools import product
from math import exp, fsum, log
from pathlib import Path
from random import Random
from types import SimpleNamespace
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import vocabulary_tilt as model
from tools.E2194_span import SignLaw


def main():
    started = time.monotonic()
    rng = Random(2220001)
    maximum = 0.
    words_checked = draws = partitions = 0
    for glyphs in (2,3):
        alphabet = tuple("abc"[:glyphs])+(" ",)
        texts = [" ".join("".join(rng.choices(alphabet[:-1],k=rng.randrange(1,6)))
                          for _ in range(4))+" " for _ in range(15)]
        prior = SignLaw(texts,alphabet)
        rows = model.WordRows(prior)
        auditor = model.AuditWordRows(prior)
        for snapshot in range(3):
            for width in range(1,5):
                universe = ["".join(word) for word in product(alphabet[:-1],repeat=width)]
                for selected in (set(),set(universe),set(universe[::2])):
                    compiled = model.compile_stock(selected,alphabet)
                    left = model.WordKernel(rows,compiled,width)
                    right = model.WordKernel(auditor,compiled,width,True)
                    maximum = max(maximum,abs(left.normalizer-right.normalizer))
                    masses = [exp(model.word_log_probability(rows,word,left.normalizer)) for word in universe]
                    assert abs(fsum(masses)-1) < 1e-12
                    for offset in (-1.,0.,1.):
                        denominator = fsum(p*exp(offset*(word not in selected))
                                           for word,p in zip(universe,masses,strict=True))
                        for word,p in zip(universe,masses,strict=True):
                            expected = p*exp(offset*(word not in selected))/denominator
                            actual = exp(left.log_probability(word,selected,offset))
                            checked = exp(right.log_probability(word,selected,offset))
                            maximum = max(maximum,abs(actual-expected),abs(actual-checked))
                            assert abs(actual-expected) < 1e-11
                            words_checked += 1
                        total = fsum(exp(left.log_probability(word,selected,offset)) for word in universe)
                        assert abs(total-1) < 1e-11
                        partitions += 1
                        for attempts in (0,128):
                            before = rows.counts.copy()
                            word,_,fallback = left.draw(offset,selected,rng,attempts)
                            assert word in universe and np.array_equal(before,rows.counts)
                            draws += 1
                        # Force a positive-complement computation even away from cancellation.
                        old_known,old_unknown = left.log_known,left.log_unknown
                        if selected and len(selected)<len(universe):
                            left.prepare_exclusion()
                            assert abs(exp(left.log_known)-exp(old_known)) < 1e-12
                            assert abs(exp(left.log_unknown)-exp(old_unknown)) < 1e-12
            word = "".join(rng.choices(alphabet[:-1],k=7))
            rows.observe_word(word)
            auditor.observe_word(word)
            assert np.array_equal(rows.counts,auditor.counts)
            assert np.max(abs(rows.p-auditor.p)) < 1e-14
            rows.reset_context()
            auditor.reset_context()
    # Rare unfamiliar branches remain sampleable after a deterministic fallback.
    alphabet = ("a","b"," ")
    p = np.empty((4,4,3))
    p[:] = [.99-1e-12,1e-12,.01]
    prior = SimpleNamespace(p=p,start=3,alphabet=alphabet,index={c:i for i,c in enumerate(alphabet)})
    rows = model.WordRows(prior)
    stock = {"a"*512}
    kernel = model.WordKernel(rows,model.compile_stock(stock,alphabet),512)
    assert np.isfinite(kernel.log_unknown) and kernel.log_unknown < -10
    rare = kernel.exclusion_draw(rng)
    assert len(rare)==512 and rare not in stock
    assert abs(float(np.logaddexp(kernel.log_known,kernel.log_unknown))) < 1e-9
    # The ordinary rejection route and a zero-attempt fallback both retain class support.
    small = {"a"}
    kernel = model.WordKernel(rows,model.compile_stock(small,alphabet),1)
    for attempts in (0,128):
        word,_,fallback = kernel.draw(40.,small,rng,attempts)
        assert word=="b" and fallback
        draws += 1

    events = [(log(.25),log(.75),i<90,1.) for i in range(100)]
    fitted = model.fit_offset(events)
    assert fitted["status"]=="FINITE_OFFSET" and abs(fitted["offset"]-log(3))<1e-12
    reverse = model.fit_offset([(log(.25),log(.75),i<50,1.) for i in range(100)])
    assert abs(reverse["offset"]+log(3))<1e-12
    assert model.fit_offset([(log(.25),log(.75),True,1.)])["status"]=="UNIDENTIFIED_FINITE_OFFSET"
    assert model.fit_offset([(-np.inf,0.,True,1.)])["status"]=="UNIDENTIFIED_FINITE_OFFSET"
    proof = dict(status="PASS",seconds=time.monotonic()-started,
        maximum_delta=maximum,word_density_checks=words_checked,normalized_partitions=partitions,
        conditional_draws=draws,rare_width512_positive_complement=True,
        source_observation_during_draws=False,opposed_finite_offsets=True,
        unidentified_offset_guards=2,actual_payload_reads=0,protected_payload_reads=0)
    out=ROOT/"results/preparation/20261119_vocabulary_calibration"
    out.mkdir(parents=True,exist_ok=True)
    (out/"math_qualification.json").write_text(json.dumps(proof,indent=2)+"\n")
    print(proof)


if __name__=="__main__":
    main()
