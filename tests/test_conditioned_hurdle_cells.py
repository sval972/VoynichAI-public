from collections import defaultdict
from itertools import product
from math import exp,fsum,isfinite,log
from random import Random
import numpy as np
import pytest
from src.statistics.factored_word_rows import FactoredPrior,compile_stock
from src.statistics.productive_profile_state import productive_prior
from src.statistics.shared_vocabulary_reuse import MutationIndex
from src.statistics.conditioned_hurdle_cells import EdgeComplementDraw,cell_key,draw_cell
from src.statistics.hurdle_edge_cells import edge_exclusion_log_mass
from src.statistics.stopped_word_stock import word_log_probability
from src.statistics.profile_factor_crossover import factor_logs,draw_factor,MODES
from tools import productive_profile_study as old


def fixture(equal=False):
    alphabet=tuple('ab ');p=FactoredPrior(['aaaa aaab abba bbbb baaa ','abab abbb bbaa '],alphabet)
    stock=frozenset(('aaaa','abba','bbbb','aa'))
    profiles=[productive_prior(p,[s]) for s in ('aaaa aaab aaaa aaba ','bbbb bbab bbbb bbba ')]
    if equal:profiles=[p,p]
    return dict(prior=p,profiles=profiles,mixture_prior=[.4,.6],stock=stock,compiled=compile_stock(stock,alphabet),
                light_index=MutationIndex(stock,alphabet),vocabulary_offset=.4,return_offsets=[.7,-.3],substitution_weights=[.5,.25,.25])


def snapshot(fit,audit=False):
    rows,memory=old.histories(fit,audit,True)
    for word in ('aaaa','aaba','babb'):
        for row in rows:row.observe_word(word)
        memory.observe(word,True)
    return rows,memory


class ForcedWord:
    def __init__(self,word):self.word=word;self.middle=1;self.probability=1.
    def choices(self,population,weights,k):
        assert k==1
        if isinstance(population[0],str):value=self.word
        else:value={'a':0,'b':1}[self.word[self.middle]];self.middle+=1
        at=list(population).index(value);total=fsum(weights);assert weights[at]>0
        self.probability*=float(weights[at])/total
        return [value]


def test_positive_excluded_edge_paths_and_every_sampler_path():
    fit=fixture()
    for audit in (False,True):
        rows,_=snapshot(fit,audit);row=rows[0]
        for width in range(3,7):
            for first,last in product('ab',repeat=2):
                words=[first+''.join(x)+last for x in product('ab',repeat=width-2)]
                for excluded in ((),words[::3],words[:-1],words):
                    law=EdgeComplementDraw(row,width,first,last,excluded,audit)
                    direct=fsum(exp(word_log_probability(row,w,0.)) for w in words if w not in excluded)
                    reference=edge_exclusion_log_mass(row,width,first,last,excluded)
                    if direct==0:
                        assert not isfinite(law.raw_log_mass)
                        with pytest.raises(AssertionError):law.draw(Random(1))
                        continue
                    assert abs(log(direct)-law.raw_log_mass)<1e-12 and abs(reference-law.raw_log_mass)<1e-12
                    assert abs(fsum(exp(law.log_probability(w)) for w in words)-1)<1e-12
                    for w in words:
                        if w in excluded:continue
                        rng=ForcedWord(w);assert law.draw(rng)==w
                        assert abs(rng.probability-exp(law.log_probability(w)))<1e-12


def test_every_actual_hurdle_cell_draw_matches_finite_conditional_density():
    fit=fixture()
    for audit in (False,True):
        rows,memory=snapshot(fit,audit)
        for width in range(1,6):
            words=[''.join(x) for x in product('ab',repeat=width)]
            for row in rows:
                law=old.reused.make_baseline(row,memory,fit,width,audit)
                probabilities={w:exp(law.log_probability(w)) for w in words};cells=defaultdict(float)
                for w,p in probabilities.items():cells[cell_key(law,w)]+=p
                for w,p in probabilities.items():
                    rng=ForcedWord(w);assert draw_cell(law,cell_key(law,w),rng,audit)==w
                    assert abs(rng.probability-p/cells[cell_key(law,w)])<1e-12


def test_crossed_laws_normalize_and_preserve_their_prospective_cell_margins():
    fit=fixture();rows,memory=snapshot(fit);words=[''.join(x) for x in product('ab',repeat=4)]
    laws=[old.reused.make_baseline(row,memory,fit,4,False) for row in rows]
    base={w:exp(laws[2].log_probability(w)) for w in words}
    mixture={w:fsum(p*exp(law.log_probability(w)) for p,law in zip(fit['mixture_prior'],laws[:2])) for w in words}
    base_cells=defaultdict(float);mixed_cells=defaultdict(float)
    for w in words:base_cells[cell_key(laws[2],w)]+=base[w];mixed_cells[cell_key(laws[2],w)]+=mixture[w]
    crossed=[{},{}]
    for w in words:
        actual=factor_logs(laws,fit['mixture_prior'],w)
        c=cell_key(laws[2],w);expected=(base_cells[c]*mixture[w]/mixed_cells[c],mixed_cells[c]*base[w]/base_cells[c])
        for i in (0,1):
            crossed[i][w]=exp(actual[i]);assert abs(crossed[i][w]-expected[i])<1e-12
    for i,celllaw in enumerate((base_cells,mixed_cells)):
        assert abs(fsum(crossed[i].values())-1)<1e-12
        for c,target in celllaw.items():assert abs(fsum(p for w,p in crossed[i].items() if cell_key(laws[2],w)==c)-target)<1e-12
    for mi,mode in enumerate(MODES):
        rng=Random(731+mi);n=4000;counts=defaultdict(int)
        for _ in range(n):counts[draw_factor(laws,fit['mixture_prior'],mode,rng)]+=1
        assert max(abs(counts[w]/n-p) for w,p in crossed[mi].items())<.035


def test_seeded_audit_draws_match_and_prototypes_do_not_observe_histories():
    fit=fixture();rp,mp=snapshot(fit);ra,ma=snapshot(fit,True)
    lp=[old.reused.make_baseline(r,mp,fit,4,False) for r in rp]
    la=[old.reused.make_baseline(r,ma,fit,4,True) for r in ra]
    before=[r.counts.copy() for r in rp]
    for mode in MODES:
        for seed in range(200):assert draw_factor(lp,fit['mixture_prior'],mode,Random(seed))==draw_factor(la,fit['mixture_prior'],mode,Random(seed),True)
    assert all(np.array_equal(x,r.counts) for x,r in zip(before,rp))
    equal=fixture(True);rows,memory=snapshot(equal)
    laws=[old.reused.make_baseline(r,memory,equal,4,False) for r in rows]
    for w in map(''.join,product('ab',repeat=4)):
        logs=factor_logs(laws,equal['mixture_prior'],w)
        assert max(abs(x-laws[2].log_probability(w)) for x in logs)<1e-12


def test_width_limits_and_long_positive_exclusion_do_not_underflow():
    fit=fixture();rows,_=snapshot(fit)
    for audit in (False,True):
        for width in (1,2,512):
            word='a'*width;law=EdgeComplementDraw(rows[0],width,'a','a',(),audit)
            assert isfinite(law.raw_log_mass) and isfinite(law.log_probability(word))
            out=law.draw(Random(37));assert len(out)==width and out[0]==out[-1]=='a'
        forbidden='a'*512
        long=EdgeComplementDraw(rows[0],512,'a','a',(forbidden,),audit)
        assert isfinite(long.raw_log_mass)
        assert abs(long.raw_log_mass-edge_exclusion_log_mass(rows[0],512,'a','a',(forbidden,)))<1e-8
        out=long.draw(Random(71));assert len(out)==512 and out[0]==out[-1]=='a' and out!=forbidden
        empty=EdgeComplementDraw(rows[0],1,'a','b',(),audit)
        assert not isfinite(empty.raw_log_mass)
