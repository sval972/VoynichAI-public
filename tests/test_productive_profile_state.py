from fractions import Fraction as F
from itertools import product
from math import exp,fsum,log,log2
from random import Random
import numpy as np
from src.statistics.productive_profile_state import (
    productive_prior,ProfileFilter,DirectProfileFilter,ProfileSchedules)
from src.statistics.factored_word_rows import FactoredPrior,FactoredWordRows,compile_stock
from src.statistics.counter_word_rows import CounterWordRows
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.shared_vocabulary_reuse import Memory,MutationIndex,ReuseKernel
from src.statistics.return_hurdle import HurdleKernel
from tools.productive_profile_oracle import prior as oracle_prior


def exact_density(seq,probability,mode):
    prior=(F(2,5),F(3,5));result=F(1)
    size={'WORD_RESET':1,'RECORD':4,'PAGE':8}[mode]
    for i in range(0,len(seq),size):
        p=[]
        for z in (0,1):
            x=prior[z]
            for c in seq[i:i+size]:x*=probability[z] if c else 1-probability[z]
            p.append(x)
        result*=sum(p)
    return result


def test_exact_schedules_normalize_and_planted_predictions():
    for probability in ((F(99,100),F(1,100)),(F(51,100),F(49,100)),(F(2,5),F(2,5))):
        laws={mode:{} for mode in ('WORD_RESET','RECORD','PAGE')}
        for seq in product((0,1),repeat=8):
            a=ProfileSchedules((.4,.6));b=ProfileSchedules((.4,.6),True)
            sums=[0.,0.,0.]
            for i,c in enumerate(seq):
                if i%4==0:a.begin_record();b.begin_record()
                logs=[log(float(p if c else 1-p)) for p in probability]
                x,y=a.observe(logs),b.observe(logs)
                assert max(abs(xx-yy) for xx,yy in zip(x,y))<2e-14
                sums=[xx+yy for xx,yy in zip(sums,x)]
            for mode,total in zip(laws,sums):
                exact=exact_density(seq,probability,mode);laws[mode][seq]=exact
                assert abs(exp(total)-float(exact))<3e-14
        assert all(sum(law.values())==1 for law in laws.values())
        kl=fsum(float(p)*log2(float(p/laws['RECORD'][seq]))/8 for seq,p in laws['PAGE'].items())
        if probability[0]==F(99,100):assert kl>.02
        else:assert abs(kl)<.02
        # All three laws have the same every-position individual marginal.
        for j in range(8):
            values=[sum(p for seq,p in law.items() if seq[j]) for law in laws.values()]
            assert values[0]==values[1]==values[2]


def test_positive_hierarchical_profile_prior_and_factorization():
    pooled=FactoredPrior(['aa ab ba bb ','aba aab '],tuple('ab '))
    for audit in (False,True):
        chosen=productive_prior(pooled,['aa aa aab '],audit)
        oracle=oracle_prior(['aa ab ba bb ','aba aab '],['aa aa aab '],tuple('ab '))
        assert np.max(abs(oracle.p-chosen.p))<1e-15
        assert np.array_equal(chosen.first_rows,pooled.first_rows)
        expected=np.zeros_like(chosen.p)
        for a in range(chosen.start+1):
            for b in range(chosen.start+1):
                n=sum(int(x) for x,aa,bb in zip(chosen.triple_counts,chosen.triple_a,chosen.triple_b) if aa==a and bb==b)
                for c in range(chosen.start):
                    count=sum(int(x) for x,aa,bb,cc in zip(chosen.triple_counts,chosen.triple_a,chosen.triple_b,chosen.triple_c) if (aa,bb,cc)==(a,b,c))
                    expected[a,b,c]=(20*pooled.first_rows[b,c]+count)/(20+n)
        assert np.max(abs(expected-chosen.p))<1e-15
        p=FactoredWordRows(chosen);q=CounterWordRows(chosen)
        for word in ('aa','ab','bba'):
            p.observe_word(word);q.observe_word(word)
        assert np.max(abs(p.p-q.p))<1e-15
        assert abs(p.harmonics(3)[1][-1]-q.harmonics(3)[1][-1])<1e-14


def kernel(rows,memory,stock,alphabet,audit):
    fresh=FactoredVocabularyKernel(rows,compile_stock(stock,alphabet),2,audit)
    reuse=ReuseKernel(fresh,memory,MutationIndex(stock,alphabet,audit),audit,include_substitutions=False)
    return HurdleKernel(reuse,.4,(.7,-.3),(.5,.25,.25),audit)


def test_actual_hurdle_composition_normalization_and_history_update():
    alphabet=tuple('ab ');pooled=FactoredPrior(['aa ab bb ','ba aa '],alphabet)
    priors=[productive_prior(pooled,[text]) for text in ('aa aa ab ','bb bb ba ')]
    stock=frozenset(('aa','bb'));words=[''.join(w) for w in product('ab',repeat=2)]
    totals=np.zeros(3)
    for seq in product(words,repeat=2):
        scored=[]
        for audit in (False,True):
            rows=[CounterWordRows(p) if audit else FactoredWordRows(p) for p in priors]
            memory=Memory();memory.observe('aa',True)
            schedules=ProfileSchedules((.4,.6),audit);schedules.begin_record();sums=np.zeros(3)
            for j,w in enumerate(seq):
                laws=[kernel(r,memory,stock,alphabet,audit) for r in rows]
                assert all(abs(fsum(exp(law.log_probability(u)) for u in words)-1)<1e-12 for law in laws)
                logs=[law.log_probability(w) for law in laws]
                sums+=schedules.observe(logs)
                for r in rows:r.observe_word(w)
                memory.observe(w,j+1<len(seq))
            scored.append(sums)
        assert np.max(abs(scored[0]-scored[1]))<1e-12
        totals+=np.exp(scored[0])
    assert np.max(abs(totals-1))<1e-12


def test_identity_reset_preserves_component_history_and_wrong_update_detected():
    p=ProfileSchedules((.4,.6));p.begin_record()
    first=p.observe([log(.99),log(.01)])
    posterior=p.states['PAGE'].weights()
    p.begin_record()
    assert p.states['PAGE'].weights()==posterior
    assert max(abs(x-y) for x,y in zip(p.states['RECORD'].weights(),(.4,.6)))<1e-15
    second=p.observe([log(.01),log(.99)])
    assert abs(second[1]-second[0])<1e-15 and second[2]<second[0]
    # Omitting the full word likelihood would incorrectly leave page prior fixed.
    wrong=log(.4*.01+.6*.99)
    assert abs(wrong-second[2])>.1


def test_long_word_profile_normalizers_and_positive_support():
    from math import isfinite
    pooled=FactoredPrior(['ab ba aa bb '],tuple('ab '))
    chosen=productive_prior(pooled,['aa aa aa '])
    a,b=FactoredWordRows(chosen),CounterWordRows(chosen)
    # Actual maximum supported word length, including dense forward comparison.
    ha,sa=a.harmonics(512);hb,sb=b.harmonics(512)
    normalizer=log(fsum(a.p[a.a,a.b,:a.glyphs]*ha[511][a.b,:a.glyphs]))+sa[511]
    assert isfinite(normalizer) and abs(normalizer-b.forward_normalizer(512))<1e-9
    assert np.max(abs(ha[-1]-hb[-1]))<1e-12
