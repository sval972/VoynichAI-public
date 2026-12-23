"""Known answers for normalized recurrence-category preference."""

from itertools import product
from math import exp, fsum, log
from random import Random

from src.statistics import repeat_relation as model, scaffold_reuse as baseline


class Component:
    def word_log(self,word):
        assert word in Stock.alphabet
        return log(.2)


class Stock:
    vocabulary = frozenset(('aaaa','aaab','bbbb'))
    alphabet = ('aaaa','aaab','aabb','bbbb','zzzz')
    prior = log(.5),log(.5)
    components = Component(),Component()
    q_rates = ({(0,-1):0.,(1,0):0.,(2,0):0.},)*2

    def key(self,word):
        return 4,4,0,0

    def probabilities(self,word):
        assert word in self.alphabet
        return .2,.2

    def factor(self,z,role,previous_y,q):
        return 1.


def qualify():
    stock = Stock()
    small_key = lambda word:None if 'z' in word else (len(word),int(word[0]=='q'))
    augmented,unmapped = model.augment({'aa','qa'}, {'aa','qa'}, ('a','b','q','z'), small_key, lambda:None)
    assert augmented=={'ab','aq','ba','qb','qq'} and unmapped>0
    template = model.Template(stock,{'aabb'})
    assert template.neighbors('aaab',stock.key('aaab'))==('aaaa','aabb')
    checked = 0
    for n in range(4):
        for prefix in product(stock.alphabet,repeat=n):
            state = model.History(template)
            for w in prefix:
                state.observe(w)
            for law in model.LAWS:
                history = set(prefix)
                eligible = template.vocabulary | history
                target = history if law=='EXACT' else history | {w for w in eligible
                    if any(sum(x!=y for x,y in zip(w,p,strict=True))==1 for p in history)}
                for eta in model.GRID:
                    if law=='BASE':
                        eta = 0.
                    probabilities = []
                    for word in stock.alphabet:
                        a,_ = model.event(state,word,1,stock.prior)
                        b,_ = model.event(state,word,1,stock.prior,True)
                        assert a==b
                        probability = .2*exp(model.gain(a,law,eta))
                        wanted = (.2 if word not in eligible else
                                  .2*(1+eta*(word in target))/(1+eta*len(target)/len(eligible)))
                        assert abs(probability-wanted)<1e-14
                        probabilities.append(probability)
                        checked += 1
                    assert abs(fsum(probabilities)-1)<1e-14
    assert model.fit_strength([None],'EXACT')[0]==0

    def draw(component,q,rng):
        assert q==0
        return rng.choice(stock.alphabet)

    recovered = {}
    for j,truth in enumerate(model.LAWS[1:]):
        rng = Random(158401+j)
        rows = []
        for i in range(1400):
            state = model.History(template)
            p = stock.prior
            size = 5+i%4
            events = []
            for k in range(size):
                role = baseline.position(k,size)
                probe = model.History(template)
                for w in state.words:
                    probe.observe(w)
                word,updated = model.sample(state,role,p,truth,4.,rng,draw)
                item,p = model.event(probe,word,role,p)
                assert p==updated
                events.append(item)
            rows.append(events)
        fitting,held = [[item for row in part for item in row] for part in (rows[:700],rows[700:])]
        rates = {law:model.fit_strength(fitting,law)[0] for law in model.LAWS[1:]}
        gains = {law:fsum(model.gain(x,law,rates[law]) for x in held)/(len(held)*log(2)) for law in rates}
        rival = next(law for law in rates if law!=truth)
        assert gains[truth]>.01 and gains[truth]-gains[rival]>.01
        recovered[truth] = dict(strengths=rates,gains=gains,test_words=len(held))
    return dict(status='PASS',source_payload_reads=0,exact_finite_scaffold_comparisons=checked,
                complete_probability_normalized=True,matched_stock=True,zero_rate_identity=True,
                sampler_known_answers=recovered)
