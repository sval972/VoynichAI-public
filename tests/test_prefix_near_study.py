from collections import Counter
from itertools import product
from math import exp,fsum
from copy import deepcopy
import numpy as np
import pytest
from tests.test_profile_factor_study import fixture
from tools import prefix_near_study as study
from tools import productive_profile_study as old

def test_weighted_neighborhood_matches_complete_finite_law_and_both_paths():
    fit=fixture();support=[''.join(x) for x in product('ab',repeat=4)]
    for audit in (False,True):
        rows,memory=old.histories(fit,audit,True)
        for w in ('aaaa','aaba','babb'):
            for row in rows:row.observe_word(w)
            memory.observe(w,True)
        laws=[old.reused.make_baseline(r,memory,fit,4,audit) for r in rows]
        donors=Counter(aaaa=2,aaba=1,bbbb=1);previous=Counter(aaaa=3,babb=2)
        got,_=study.component_expectations(laws,donors,previous,4,tuple('ab'),audit)
        for i,law in enumerate(laws):
            p={w:exp(law.log_probability(w)) for w in support};assert abs(fsum(p.values())-1)<1e-12
            expected=[fsum(p[w]*sum(n for d,n in donors.items() if sum(a!=b for a,b in zip(d,w))==1) for w in support),
                fsum(p[w]*donors[w] for w in support),fsum(p[w]*previous[w] for w in support),
                fsum(p[w] for w in support if w not in fit['stock'])]
            assert np.max(abs(got[i]-expected))<1e-12

def test_empty_width_endpoints_and_overlaps_keep_multiplicity():
    class Fresh:
        def adjusted(self,offset):return .25,0.
    class Law:
        vocabulary_offset=0
        kernel=type('K',(),dict(fresh=Fresh()))()
        def log_probability(self,w):
            from math import log
            return -len(w)*log(2)
    for width in (1,2,4):
        donors=Counter({'a'*width:2,'b'*width:3});law=Law()
        for audit in (False,True):
            x,_=study.component_expectations([law],donors,Counter(),width,tuple('ab'),audit)
            assert abs(x[0,0]-5*width/2**width)<1e-12
            assert abs(x[0,1]-5/2**width)<1e-12 and x[0,2]==0
    with pytest.raises(AssertionError):study.component_expectations([Law()],Counter(aa=1),Counter(),1,tuple('ab'))

def test_forecasts_reproduce_full_scores_without_supplying_target_to_expectation():
    fit=fixture();records=[dict(page='OWNr',locus='r.1',text='aaaa aaba aaaa bbbb'),
        dict(page='OWNr',locus='r.2',text='babb ba aa'),dict(page='OWNv',locus='v.1',text='aaba aaaa')]
    original=old.forecast(records,fit,False,lambda:None)
    p,dp,_=study.forecast(records,fit,False,lambda:None);a,da,_=study.forecast(records,fit,True,lambda:None)
    assert dp==da==[10,10,12,9]
    for new,audit,prior in zip(p,a,original):
        assert new['observed']==audit['observed']
        assert np.max(abs(np.array(new['expected'])-audit['expected']))<1e-12
        assert max(abs(x-y) for x,y in zip(new['scores'],prior['scores']))<1e-12
    assert p[1]['observed'][0]==1 and p[2]['observed'][:2]==[1,1]
    changed=deepcopy(records);changed[0]['text']='aaaa bbbb aaaa bbbb'
    q,_,_=study.forecast(changed,fit,False,lambda:None)
    assert q[1]['expected']==p[1]['expected'] # same prefix/width, different current target
    assert q[2]['expected']!=p[2]['expected'] # later history legitimately changes

def book_with_gap(gap):
    book={}
    for i in range(25):
        words=[dict(observed=[1,0,0,0],expected=[[1-gap,0,0,0] for _ in study.MODELS]) for _ in range(10)]
        book[str(i)]=dict(words=words,records=8,denominators=[10,10,0,10],same_width_pairs=10)
    return book

def test_supported_assessment_opposite_calibrated_and_missing_worlds():
    for gap,status in ((.04,'POSITIVE'),(-.04,'NEGATIVE'),(0.,'EQUIVALENT')):
        p=study.assess(book_with_gap(gap),0);a=study.assess(book_with_gap(gap),0,True)
        assert p['support']['passes'] and p['tests']['WORD_RESET']['NEAR']['status']==status
        assert p==a
        assert p['tests']['WORD_RESET']['ADJACENT_EXACT']['groups_with_positive_denominator']==0
        assert p['tests']['WORD_RESET']['ADJACENT_EXACT']['status']=='EQUIVALENT'
    b=book_with_gap(.04)
    for row in b.values():row['records']=1
    assert study.assess(b,0)['tests']['WORD_RESET']['NEAR']['status']=='UNASSESSABLE'
    view=lambda status:dict(assessment=dict(support=dict(passes=True),tests={'WORD_RESET':{'NEAR':dict(status=status)}}))
    for status,answer in (('POSITIVE','OBSERVED_PREFIX_NEAR_SHORTFALL'),('NEGATIVE','OBSERVED_PREFIX_NEAR_OVERPREDICTION'),('EQUIVALENT','OBSERVED_PREFIX_NEAR_WITHIN_PRACTICAL_BAND')):
        assert study.verdict(dict(ZL_EVA=view(status),IT_EVA=view(status)))==answer
    assert study.verdict(dict(ZL_EVA=view('POSITIVE'),IT_EVA=view('OPEN')))=='OPEN_OR_MIXED_OBSERVED_PREFIX_NEAR'
    assert study.verdict({})=='UNASSESSABLE_OBSERVED_PREFIX_NEAR'

def test_output_reconstruction_and_role_source_guards():
    from tools.prefix_near_verify import reconstruct
    from tools.prefix_near_runner import validate,NATIVE_SOURCES
    fit=fixture();records=[dict(page='OWNr',locus='r.1',text='aaaa aaba aaaa bbbb'),dict(page='OWNr',locus='r.2',text='babb ba aa')]
    words,den,_=study.forecast(records,fit,False,lambda:None)
    rebuilt,rd=reconstruct(records,fit,lambda:None)
    assert den==rd
    for w,x in zip(words,rebuilt):
        assert w['observed']==x['observed']
        assert np.max(abs(np.array(w['expected'])-x['expected']))<1e-12
        assert max(abs(a-b) for a,b in zip(w['scores'],x['scores']))<1e-12
    s=dict(owned=False,status='FROZEN_READY',id='E999999',out='results/E999999',source_role='DERIVED_TRAIN_OBSERVED_PREFIX_NEAR',
        sources=NATIVE_SOURCES.copy(),source_order=list(NATIVE_SOURCES),bindings={})
    assert validate(s,False)[0]==NATIVE_SOURCES
    bad=deepcopy(s);bad['source_role']='DERIVED_TRAIN_PROFILE_FACTOR_CROSSOVER'
    with pytest.raises(AssertionError):validate(bad,False)
    bad=deepcopy(s);bad['sources']={p:'WRONG_SHA' for p in s['sources']}
    with pytest.raises(AssertionError):validate(bad,False)
    bad=deepcopy(s);bad['source_order']=[s['source_order'][0]]*2
    with pytest.raises(AssertionError):validate(bad,False)
    bad=deepcopy(s);bad.update(owned=True,status='OWNED_FROZEN',owned_root='results/preparation/20261121_prefix_near/owned/x',
        out='results/preparation/20261121_prefix_near/owned/x/study',layout='results/preparation/20261121_prefix_near/owned/x/layout.json',
        source_role='OWNED_INVENTED_OBSERVED_PREFIX_NEAR');bad['bindings'][bad['layout']]='BOUND'
    with pytest.raises(AssertionError):validate(bad,True)

def test_actual_normalized_teacher_worlds_exercise_calibration_signs():
    fit=fixture();rows,memory=old.histories(fit,False,True)
    law=old.reused.make_baseline(rows[0],memory,fit,4,False)
    words=[''.join(x) for x in product('ab',repeat=4)];donors=Counter(aaaa=2,aaba=1,bbbb=1)
    h={w:sum(n for d,n in donors.items() if sum(a!=b for a,b in zip(d,w))==1) for w in words}
    probabilities={w:exp(law.log_probability(w)) for w in words}
    expected=fsum(probabilities[w]*h[w] for w in words)
    assert abs(fsum(probabilities.values())-1)<1e-12
    # Correct law, maximally unrelated true support, maximally related true support.
    for truth_mean,status in ((expected,'EQUIVALENT'),(.5*expected+.5*min(h.values()),'NEGATIVE'),(max(h.values()),'POSITIVE')):
        book={}
        for i in range(25):
            ledger=[dict(observed=[truth_mean,0,0,0],expected=[[expected,0,0,0] for _ in study.MODELS]) for _ in range(10)]
            book[str(i)]=dict(words=ledger,records=8,denominators=[100,100,0,10],same_width_pairs=100)
        # These are exact expected moments of normalized constructed teachers;
        # not observed manuscript counts or a claim about native sample power.
        result=study.assess(book,0)
        assert result['tests']['WORD_RESET']['NEAR']['status']==status
