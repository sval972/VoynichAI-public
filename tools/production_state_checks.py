"""Known-answer controls for the line production state and its placebo."""

from itertools import product
from math import exp, fsum, log, prod
from random import Random

from src.statistics import production_state as model


class Component:
    def word_log(self, word):
        return log(.2)


class Stock:
    vocabulary = frozenset(('aaaa','bbbb','cccc','dddd'))
    alphabet = tuple(sorted(vocabulary | {'zzzz'}))
    components = Component(), Component()
    prior = log(.5), log(.5)
    q_rates = ({(0,-1):0.,(1,0):0.,(2,0):0.},)*2

    def key(self, word):
        return 4,4,0,0

    def probabilities(self, word):
        return .2,.2

    def factor(self, z, role, previous_y, q):
        return 1.


def qualify():
    stock = Stock()
    ranked = sorted(stock.vocabulary,key=model.order_key)
    marked = set(ranked[::2])

    def feature(word):
        return word in marked if word in stock.vocabulary else None

    templates = [model.Template(stock,feature,audit) for audit in (False,True)]
    a = next(iter(templates[0].tables[0].values()))
    b = next(iter(templates[1].tables[0].values()))
    assert all(abs(x-y)<1e-14 for law in model.LAWS[1:]
               for x,y in zip(a.coefficients[law],b.coefficients[law],strict=True))
    assert set(a.coefficients['GRAMMAR'])=={-.5,.5}
    assert all(abs(sum(a.tilted(law,.75,sign))-.8)<1e-14 for law in model.LAWS[1:] for sign in (-1,1))
    assert model.line_features(['zzzz'],templates[0],stock.prior)[0]==[(0.,0.)]
    complete = {law:[] for law in model.LAWS[1:]}
    neutral_lines, prefix_checks = [],0
    for words in product(stock.alphabet,repeat=4):
        xs = model.line_features(words,templates[0],stock.prior)[0]
        neutral_lines.append(xs)
        for law, values in zip(model.LAWS[1:],zip(*xs,strict=True),strict=True):
            log_gains = [list(model.gains(values,.75,audit)) for audit in (False,True)]
            for end in range(1,5):
                direct = fsum(.5*prod(1+sign*.75*x for x in values[:end]) for sign in (-1,1))
                assert all(abs(exp(fsum(gs[:end]))-direct)<1e-14 for gs in log_gains)
                prefix_checks += 2
            complete[law].append(exp(fsum(log_gains[0]))*.2**4)
    assert all(abs(fsum(values)-1)<1e-14 for values in complete.values())
    assert all(model.fit_strength(neutral_lines,audit)[0]==0 for audit in (False,True))

    def draw(component, q, rng):
        assert q==0
        return rng.choice(stock.alphabet)

    known = {}
    for i,law in enumerate(model.LAWS[1:]):
        rival = model.LAWS[2-i]
        rng = Random(157901+i)
        generator = model.Generator(templates[0],law,.75,draw)
        rows = [model.line_features(generator.sample(8+j%4,stock.prior,rng)[0],
                                    templates[0],stock.prior)[0] for j in range(1100)]
        strength,_ = model.fit_strength(rows[:550])
        assert strength==model.fit_strength(rows[:550],True)[0] and strength>0
        n = sum(map(len,rows[550:]))
        effects = {kind:fsum(g for xs in rows[550:] for g in model.gains(
                   [r[z] for r in xs],strength))/(n*log(2))
                   for z,kind in enumerate(model.LAWS[1:])}
        assert effects[law]>.01 and effects[law]-effects[rival]>.01
        known[law] = dict(strength=strength,test_words=n,gains_bits_per_word=effects)
    return dict(status='PASS',source_payload_reads=0,prefix_comparisons=prefix_checks,
                complete_distributions_normalized=True,novel_unchanged=True,iid_zero_rate=True,
                matching_bucket_mass=True,known_answers=known)
