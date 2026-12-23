"""Source-free raw-word, complete-N and width/innovation coupling qualification."""
from collections import Counter
from itertools import product
from math import exp, fsum, isfinite, log
from pathlib import Path
from random import Random
from types import SimpleNamespace
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import coupled_extent as model
from src.statistics.stopped_extent_words import ExtentLaw
from tools.E2194_span import SignLaw


def universe(letters,width):
    return ["".join(chars) for chars in product(letters,repeat=width)]


def raw_word(snapshot,word):
    first,second = snapshot.a,snapshot.b
    values = []
    for char in word:
        code = snapshot.law.index[char]
        values.append(float(snapshot.p[first,second,code]))
        first,second = second,code
    values.append(float(snapshot.p[first,second,snapshot.space]))
    result = 1.
    for value in values:
        result *= value
    return result


def complete_score(text,prior,stock,compiled,widths,kind,offset,audit=False):
    rows = model.fixed.AuditWordRows(prior) if audit else model.fixed.WordRows(prior)
    remaining = len(text)
    terms = []
    for word in text.split(" "):
        family = model.ExtentFamily(rows,stock,compiled,remaining,widths,audit)
        terms.append(family.log_probability(word,kind,offset))
        rows.observe_word(word)
        remaining -= len(word)+(len(word)<remaining)
    assert remaining == 0
    return fsum(terms)


def complete_draw(extent,prior,stock,compiled,widths,kind,offset,seed,audit=False):
    rows = model.fixed.AuditWordRows(prior) if audit else model.fixed.WordRows(prior)
    rng = Random(seed)
    remaining = extent
    words = []
    while remaining:
        family = model.ExtentFamily(rows,stock,compiled,remaining,widths,audit)
        before = rows.counts.copy()
        word = family.draw(kind,offset,rng)["word"]
        assert np.array_equal(before,rows.counts)
        rows.observe_word(word)
        words.append(word)
        remaining -= len(word)+(len(word)<remaining)
    text = " ".join(words)
    assert len(text) == extent
    return text


def main():
    started = time.monotonic()
    rng = Random(2223001)
    maximum = 0.
    density_checks = partitions = kernel_checks = 0
    for glyphs in (2,3):
        alphabet = tuple("abc"[:glyphs])+(" ",)
        texts = [" ".join("".join(rng.choices(alphabet[:-1],k=rng.randrange(1,5)))
                          for _ in range(5))+" " for _ in range(10)]
        prior = SignLaw(texts,alphabet)
        rows = model.fixed.WordRows(prior)
        auditor = model.fixed.AuditWordRows(prior)
        widths = ExtentLaw(Counter({1:7,2:9,3:4}),6,8)
        for remaining in range(1,6 if glyphs == 2 else 5):
            words = [word for width in model.original.feasible(remaining)
                     for word in universe(alphabet[:-1],width)]
            for stock in (set(),set(words[::3]),set(words)):
                compiled = model.fixed.compile_stock(stock,alphabet)
                family = model.ExtentFamily(rows,stock,compiled,remaining,widths)
                checked = model.ExtentFamily(auditor,stock,compiled,remaining,widths,True)
                raw = {word:raw_word(family.snapshot,word) for word in words}
                raw_by_width = {width:fsum(value for word,value in raw.items() if len(word) == width)
                                for width in family.allowed}
                assert abs(exp(family.raw_normalizer)-fsum(raw.values())) < 1e-12
                maximum = max(maximum,abs(family.raw_normalizer-checked.raw_normalizer))
                for width in family.allowed:
                    baseline = model.fixed.WordKernel(rows,compiled,width)
                    cached = family.kernel(width)
                    maximum = max(maximum,abs(baseline.normalizer-cached.normalizer))
                    assert abs(baseline.normalizer-cached.normalizer) < 1e-11
                    kernel_checks += 1
                allowed,renewal_values = widths.weights(remaining,True)
                renewal = dict(zip(allowed,renewal_values,strict=True))
                for offset in (-1.,0.,1.):
                    tilted = {word:value*exp(offset*(word not in stock)) for word,value in raw.items()}
                    by_width = {width:fsum(value for word,value in tilted.items() if len(word) == width)
                                for width in family.allowed}
                    for kind in model.MODELS:
                        values = []
                        for word in words:
                            width = len(word)
                            if kind == "JOINT":
                                expected = tilted[word]/fsum(tilted.values())
                            else:
                                width_mass = (raw_by_width[width]/fsum(raw.values())
                                    if kind == "CONDITIONAL_ENDO" else renewal[width]/fsum(renewal.values()))
                                expected = width_mass*tilted[word]/by_width[width]
                            actual = exp(family.log_probability(word,kind,offset))
                            audited = exp(checked.log_probability(word,kind,offset))
                            maximum = max(maximum,abs(actual-expected),abs(actual-audited))
                            assert abs(actual-expected) < 1e-11 and abs(actual-audited) < 1e-11
                            values.append(actual)
                            density_checks += 1
                        assert abs(fsum(values)-1) < 1e-11
                        unknown = fsum(value for word,value in zip(words,values,strict=True) if word not in stock)
                        expected_width = fsum(len(word)*value for word,value in zip(words,values,strict=True))
                        assert abs(unknown-family.expected_unknown(kind,offset)) < 1e-11
                        assert abs(expected_width-family.expected_width(kind,offset)) < 1e-11
                        partitions += 1
                        left = family.draw(kind,offset,Random(19))["word"]
                        right = checked.draw(kind,offset,Random(19))["word"]
                        assert left == right
                for word in words:
                    assert abs(family.log_probability(word,"JOINT",0.)-
                               family.log_probability(word,"CONDITIONAL_ENDO",0.)) < 1e-11
        rows.observe_word("aba")
        auditor.observe_word("aba")
        assert np.array_equal(rows.counts,auditor.counts)

    alphabet = tuple("ab ")
    prior = SignLaw(["aba bba aa b aba "]*4,alphabet)
    stock = {"a","bb","aba"}
    compiled = model.fixed.compile_stock(stock,alphabet)
    widths = ExtentLaw(Counter({1:7,2:9,3:4}),6,8)
    complete_checks = complete_partitions = 0
    for extent in range(1,7):
        texts = ["".join(chars) for chars in product(alphabet,repeat=extent)]
        texts = [text for text in texts if text[0] != " " and text[-1] != " " and "  " not in text]
        for kind in model.MODELS:
            for offset in (-.7,0.,.7):
                values = [exp(complete_score(text,prior,stock,compiled,widths,kind,offset)) for text in texts]
                assert abs(fsum(values)-1) < 1e-10
                complete_checks += len(texts)
                complete_partitions += 1
                for seed in (17,23):
                    left = complete_draw(extent,prior,stock,compiled,widths,kind,offset,seed)
                    right = complete_draw(extent,prior,stock,compiled,widths,kind,offset,seed,True)
                    assert left == right
    # Opposite stock/width arrangements verify both possible directions of coupling.
    probabilities = np.empty((4,4,3))
    probabilities[:] = [.45,.45,.1]
    uniform = SimpleNamespace(p=probabilities,start=3,alphabet=alphabet,
                              index={char:i for i,char in enumerate(alphabet)})
    contrasts = {}
    for name,selected,direction in (("SHORT_KNOWN",{"a","b"},1),
                                    ("LONG_KNOWN",set(universe(alphabet[:-1],5)),-1)):
        rows = model.fixed.WordRows(uniform)
        family = model.ExtentFamily(rows,selected,model.fixed.compile_stock(selected,alphabet),5,widths)
        change = family.expected_width("JOINT",1.)-family.expected_width("JOINT",0.)
        assert direction*change > .05
        assert abs(family.expected_width("CONDITIONAL_ENDO",1.)-
                   family.expected_width("CONDITIONAL_ENDO",0.)) < 1e-12
        assert family.expected_unknown("JOINT",1.) > family.expected_unknown("JOINT",0.)
        contrasts[name] = dict(joint_width_change=change,
            unknown_change=family.expected_unknown("JOINT",1.)-family.expected_unknown("JOINT",0.))

    # Width512 raw masses underflow in ordinary products and remain finite in logs.
    probabilities[:] = [.0001,.0001,.9998]
    tiny = SimpleNamespace(p=probabilities.copy(),start=3,alphabet=alphabet,
                           index={char:i for i,char in enumerate(alphabet)})
    rows = model.fixed.WordRows(tiny)
    selected = {"a"*512}
    compiled = model.fixed.compile_stock(selected,alphabet)
    wide = ExtentLaw(Counter({1:7,2:9,3:4}),6,512)
    left = model.ExtentFamily(rows,selected,compiled,512,wide)
    right = model.ExtentFamily(model.fixed.AuditWordRows(tiny),selected,compiled,512,wide,True)
    assert left.snapshot.log_masses[-1] < -700
    for kind in model.MODELS:
        for offset in (-10000.,0.,10000.):
            a = left.log_probability("a"*512,kind,offset)
            b = right.log_probability("a"*512,kind,offset)
            assert isfinite(a) and isfinite(b) and abs(a-b) < 1e-8
            maximum = max(maximum,abs(a-b))
    assert len(left.draw("JOINT",-10000.,Random(19))["word"]) == 512
    frozen = left.snapshot.p.copy()
    rows.observe_word("a")
    assert np.array_equal(frozen,left.snapshot.p)

    fitted = model.fixed.fit_offset([(log(.25),log(.75),i<90,1.) for i in range(100)])
    assert fitted["status"] == "FINITE_OFFSET" and abs(fitted["offset"]-log(3)) < 1e-12
    assert model.fixed.fit_offset([(-np.inf,0.,True,1.)])["status"] == "UNIDENTIFIED_FINITE_OFFSET"
    proof = dict(status="PASS",seconds=time.monotonic()-started,maximum_delta=maximum,
        complete_word_density_checks=density_checks,word_partitions=partitions,
        cached_fixed_width_kernel_checks=kernel_checks,complete_N_string_checks=complete_checks,
        complete_N_partitions=complete_partitions,space_masks_counts_and_widths_integrated=True,
        zero_tilt_ENDOGENOUS_identity=True,opposite_width_couplings=contrasts,
        raw_width512_underflow_preserved_in_log_domain=True,immutable_snapshot=True,
        finite_offset_and_unidentified_guards=True,actual_payload_reads=0,protected_payload_reads=0)
    out = ROOT/"results/preparation/20261119_coupled_extent"
    out.mkdir(parents=True,exist_ok=True)
    path = out/"math_qualification.json"
    assert not path.exists()
    path.write_text(json.dumps(proof,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(proof))


if __name__ == "__main__":
    main()
