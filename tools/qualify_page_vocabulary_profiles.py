"""Finite source-free normalization and distinguishability checks for page experts."""
from fractions import Fraction
from itertools import product
from math import exp, fsum, log
from pathlib import Path
from random import Random
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.page_vocabulary_profiles import ProfileIndex, ProfileFilter, MODES


def run():
    records = [dict(page="a",group="A",text="aa aa ab b"),
               dict(page="b",group="A",text="ab ab aa"),
               dict(page="c",group="C",text="bb bb ab")]
    index = ProfileIndex(records)
    assert tuple(index.prior) == (.25,.25,.5)
    assert index.stock == {"aa","ab","bb","b"}
    for width,group in index.global_widths.items():
        for page_index,page in enumerate(index.pages):
            total = fsum(index.empirical(word)[page_index] for word in group["words"])
            assert abs(total-1) < 1e-12
    assert index.empirical("b").tolist() == [1.,1.,1.]
    maximum = 0.
    normalization_cases = 0
    distinct = 0.
    marginal = {}
    alphabet = ("aa","ab","bb")
    q = dict(aa=.2,ab=.3,bb=.5)
    alpha = .65
    for mode in MODES:
        masses = []
        for sequence in product(alphabet,repeat=4):
            law = ProfileFilter(index,alpha,mode)
            total = 0.
            for position,word in enumerate(sequence):
                if position in (0,2):
                    law.begin_record()
                total += law.observe_known(word,log(q[word]))
            probability = exp(total)
            masses.append(probability)
            # Independent direct product of full expert emission laws over reset spans.
            spans = ([sequence] if mode == "PAGE" else
                     [sequence[:2],sequence[2:]] if mode == "RECORD" else
                     [[word] for word in sequence])
            direct = 1.
            for span in spans:
                direct *= fsum(float(prior)*Fraction(1)*
                    product_density(index,expert,span,q,alpha)
                    for expert,prior in enumerate(index.prior))
            maximum = max(maximum,abs(probability-direct))
            normalization_cases += 1
        assert abs(fsum(masses)-1) < 1e-12
        marginal[mode] = [exp(ProfileFilter(index,alpha,mode).observe_known(w,log(q[w]))) for w in alphabet]
    assert all(marginal[x] == marginal["PAGE"] for x in MODES)
    seq = ("aa","aa","bb","bb")
    scores = {}
    for mode in MODES:
        law = ProfileFilter(index,alpha,mode)
        score = 0.
        for i,w in enumerate(seq):
            if i%2 == 0:
                law.begin_record()
            score += law.observe_known(w,log(q[w]))
        scores[mode] = score
    distinct = max(scores.values())-min(scores.values())
    assert distinct > .01

    # Expected full likelihood chooses its own law in page and record worlds.
    planted = {}
    distributions = {}
    for true_mode in MODES:
        distribution = {}
        for sequence in product(alphabet,repeat=4):
            filter = ProfileFilter(index,alpha,true_mode)
            value = 0.
            for i,w in enumerate(sequence):
                if i%2 == 0:
                    filter.begin_record()
                value += filter.observe_known(w,log(q[w]))
            distribution[sequence] = exp(value)
        distributions[true_mode] = distribution
    for truth,distribution in distributions.items():
        means = {mode:fsum(p*log(distributions[mode][s]) for s,p in distribution.items())
                 for mode in MODES}
        assert max(means,key=means.get) == truth
        planted[truth] = means
    # Identical experts are a no-discrimination control.
    flat = ProfileIndex([dict(page="x",group="X",text="aa ab bb"),
                         dict(page="y",group="Y",text="aa ab bb")])
    identical = []
    for mode in MODES:
        law = ProfileFilter(flat,.5,mode)
        values = []
        for i,w in enumerate(seq):
            if i%2 == 0:
                law.begin_record()
            values.append(law.observe_known(w,log(q[w])))
        identical.append(values)
    same_delta = max(abs(a-b) for values in identical[1:] for a,b in zip(identical[0],values,strict=True))
    maximum = max(maximum,same_delta)
    assert same_delta < 1e-12
    # Audit filter, empty-width fallback and extreme log mass.
    p,a = ProfileFilter(index,alpha,"PAGE"),ProfileFilter(index,alpha,"PAGE",True)
    for w in seq:
        maximum = max(maximum,abs(p.observe_known(w,log(q[w]))-a.observe_known(w,log(q[w]))))
    extreme = ProfileFilter(index,.999999,"PAGE")
    assert all(x == x for x in extreme.emissions("bb",-10000))
    assert abs(fsum(exp(x) for x in extreme.log_posterior)-1) < 1e-12
    rng = Random(2232000)
    samples = [index.draw_empirical(1,index.prior,rng)[0] for _ in range(50)]
    assert set(samples) == {"b"}
    return dict(status="PASS",normalization_cases=normalization_cases,
                maximum_delta=maximum,distinct_example_log_range=distinct,
                planted_worlds=planted,initial_word_marginals=marginal,
                missing_width_backoff=True,unfamiliar_component_design="EXACT_BASE_IDENTITY")


def product_density(index,expert,span,q,alpha):
    value = 1.
    for word in span:
        value *= (1-alpha)*q[word]+alpha*index.empirical(word)[expert]
    return value


if __name__ == "__main__":
    result = run()
    print(json.dumps(result))
    if len(sys.argv) == 2:
        target = ROOT/sys.argv[1]
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("x",encoding="utf-8") as out:
            json.dump(result,out,indent=2)
            out.write("\n")
