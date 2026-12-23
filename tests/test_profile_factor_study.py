from itertools import product
from math import exp,fsum,log
from random import Random
from copy import deepcopy
import numpy as np
import pytest
from src.statistics.factored_word_rows import FactoredPrior,compile_stock
from src.statistics.productive_profile_state import productive_prior
from src.statistics.shared_vocabulary_reuse import MutationIndex
from src.statistics.profile_factor_crossover import factor_logs,MODES
from tools import productive_profile_study as old
from tools import profile_cell_study as cells
from tools import profile_factor_study as study


def fixture():
    alphabet=tuple('ab ');p=FactoredPrior(['aaaa aaab abba bbbb baaa ','abab abbb bbaa '],alphabet)
    stock=frozenset(('aaaa','abba','bbbb','aa'))
    return dict(prior=p,profiles=[productive_prior(p,[s]) for s in ('aaaa aaab aaaa aaba ','bbbb bbab bbbb bbba ')],
                mixture_prior=[.4,.6],stock=stock,compiled=compile_stock(stock,alphabet),light_index=MutationIndex(stock,alphabet),
                vocabulary_offset=.4,return_offsets=[.7,-.3],substitution_weights=[.5,.25,.25])


def snapshot(fit,audit=False):
    rows,memory=old.histories(fit,audit,True)
    for word in ('aaaa','aaba','babb'):
        for row in rows:row.observe_word(word)
        memory.observe(word,True)
    for row in rows:row.reset_context()
    return rows,memory


def actual_pair_moments(audit=False,fit=None):
    fit=fixture() if fit is None else fit
    words=[''.join(x) for x in product('ab',repeat=4)];totals=[];near=[];exact=[]
    for mi,mode in enumerate(MODES):
        rows,memory=snapshot(fit,audit);laws=[old.reused.make_baseline(r,memory,fit,4,audit) for r in rows]
        first={w:exp(factor_logs(laws,fit['mixture_prior'],w,audit)[mi]) for w in words}
        total=n=e=0.
        for w,p in first.items():
            rs,mem=snapshot(fit,audit)
            for row in rs:row.observe_word(w)
            mem.observe(w,True);ls=[old.reused.make_baseline(r,mem,fit,4,audit) for r in rs]
            second={u:exp(factor_logs(ls,fit['mixture_prior'],u,audit)[mi]) for u in words}
            assert abs(fsum(second.values())-1)<1e-12
            for u,q in second.items():
                mass=p*q;total+=mass;n+=mass*(sum(a!=b for a,b in zip(w,u))==1);e+=mass*(w==u)
        totals.append(total);near.append(n);exact.append(e)
    return dict(totals=totals,near=near,exact=exact,absolute_near_separation=abs(near[0]-near[1]))


def test_actual_adaptive_weak_laws_normalize_without_claiming_margin_separation():
    p=actual_pair_moments();a=actual_pair_moments(True)
    assert max(abs(x-y) for key in ('totals','near','exact') for x,y in zip(p[key],a[key]))<1e-12
    assert max(abs(x-1) for x in p['totals'])<1e-12
    assert 0<p['absolute_near_separation']<.002


def test_separate_strong_opposed_equal_and_outside_family_truths():
    fit=fixture()
    fit['profiles']=[productive_prior(fit['prior'],[s]*10) for s in ('aaaa aaab aaaa aaba ','bbbb bbab bbbb bbba ')]
    p=actual_pair_moments(fit=fit);a=actual_pair_moments(True,fit)
    assert max(abs(x-y) for key in ('totals','near','exact') for x,y in zip(p[key],a[key]))<1e-12
    assert max(abs(x-1) for x in p['totals'])<1e-12
    assert p['absolute_near_separation']>.002
    # Independent known truths produce opposite signed expected absolute errors.
    for true_index,sign in ((0,1),(1,-1)):
        truth=p['near'][true_index]
        delta=abs(truth-p['near'][1])-abs(truth-p['near'][0])
        assert sign*delta>.002
    equal=fixture();equal['profiles']=[equal['prior'],equal['prior']]
    missing=actual_pair_moments(fit=equal)
    assert abs(missing['near'][0]-missing['near'][1])<1e-12
    # Deterministic exact-copy truth has near rate0; both fixed laws miss it.
    assert min(p['near'])>.005 and max(p['exact'])<1-.002


def test_full_forecasts_reproduce_inherited_cell_interior_algebra():
    fit=fixture();records=[dict(page='OWNr',locus='OWNr.P.1',text='aaaa aaba bbbb'),dict(page='OWNr',locus='OWNr.P.2',text='babb ba aa')]
    inherited,_=cells.forecast(records,fit,False,lambda:None)
    p=study.forecast(records,fit,False,lambda:None);a=study.forecast(records,fit,True,lambda:None)
    for w,x,y in zip(inherited,p,a):
        expected=[w['scores']['INTERIOR'][0]-w['scores']['INTERIOR'][3],w['scores']['CELL'][0]-w['scores']['CELL'][3]]
        assert max(abs(x['scores'][i]-x['scores'][2]-expected[i]) for i in (0,1))<1e-12
        assert max(abs(u-v) for u,v in zip(x['scores'],y['scores']))<1e-12


def test_schedule_never_supplies_prototype_or_target_and_audit_draws_match():
    fit=fixture();schedule=[dict(page='OWNr',locus='OWNr.P.1',widths=[4,4,4]),dict(page='OWNr',locus='OWNr.P.2',widths=[4,2,2])]
    for mode in MODES:
        for seed in range(30):
            p=study.draw(schedule,fit,mode,seed,False,lambda:None)
            a=study.draw(schedule,fit,mode,seed,True,lambda:None)
            assert p==a and [[len(w) for w in t.split(' ')] for t in p]==[[4,4,4],[4,2,2]]
    for field in ('text','cell','query_Currier'):
        bad=deepcopy(schedule);bad[0][field]='TARGET_POISON'
        with pytest.raises(AssertionError):study.draw(bad,fit,MODES[0],1,False,lambda:None)


def test_scientific_decisions_keep_comparative_gain_and_joint_adequacy_separate():
    def view(status,joint):return dict(assessment=dict(primary_support=dict(passes=True),primary=dict(status=status),generation={m:dict(conditional_joint=joint) for m in MODES}))
    assert study.verdict({})=='UNASSESSABLE_PROFILE_FACTOR_GENERATION'
    for sign,mode in (('POSITIVE','PROFILE_INTERIOR'),('NEGATIVE','PROFILE_CELL')):
        assert study.verdict({'ZL_EVA':view(sign,False),'IT_EVA':view(sign,False)})==mode+'_COMPONENT_ADVANTAGE_ONLY'
        assert study.verdict({'ZL_EVA':view(sign,True),'IT_EVA':view(sign,True)})==mode+'_COMPONENT_ADVANTAGE_AND_CONDITIONAL_JOINT'
    assert study.verdict({'ZL_EVA':view('EQUIVALENT',False),'IT_EVA':view('EQUIVALENT',False)})=='NEAR_ERROR_WITHIN_PRACTICAL_BAND'
    assert study.verdict({'ZL_EVA':view('POSITIVE',True),'IT_EVA':view('OPEN',True)})=='OPEN_OR_MIXED_PROFILE_FACTOR_GENERATION'


def test_new_dispatch_and_resource_projection_refuse_wrong_sources_and_roles():
    from tools.profile_factor_runner import validate,NATIVE_SOURCES,conservative_projection,HARD_SECONDS
    spec=dict(owned=False,status='FROZEN_READY',id='E2237',sources=NATIVE_SOURCES.copy(),source_order=list(NATIVE_SOURCES),
              bindings={},out='results/E2237',source_role='DERIVED_TRAIN_PROFILE_FACTOR_CROSSOVER')
    assert validate(spec,False)[0]==NATIVE_SOURCES
    wrong=deepcopy(spec);wrong['source_order']=[next(iter(NATIVE_SOURCES))]*2
    with pytest.raises(AssertionError):validate(wrong,False)
    wrong=deepcopy(spec);wrong['sources']={'results/E2235/producer.json.gz':'OLD','results/E2235/producer_models.json.gz':'OLD'};wrong['source_order']=list(wrong['sources'])
    with pytest.raises(AssertionError):validate(wrong,False)
    wrong=deepcopy(spec);wrong.update(owned=True,status='OWNED_FROZEN',owned_root='results/preparation/20261121_profile_factor/owned/x',
        out='results/preparation/20261121_profile_factor/owned/x/study',layout='results/preparation/20261121_profile_factor/owned/x/layout.json',source_role='OWNED_INVENTED_PROFILE_FACTOR_CROSSOVER')
    wrong['bindings'][wrong['layout']]='FROZEN'
    with pytest.raises(AssertionError):validate(wrong,True)
    assert conservative_projection(100,100)==3900<HARD_SECONDS
    assert conservative_projection(100,500)>HARD_SECONDS
    for setup,first in ((-1,2),(1,0)):
        with pytest.raises(AssertionError):conservative_projection(setup,first)
    wrong=deepcopy(spec);wrong['producer_partial_replay_manifest']='data/metadata/UNAUTHORIZED_NATIVE_CACHE.json'
    with pytest.raises(AssertionError):validate(wrong,False)


def test_supported_complete_assessment_preserves_record_count_contract():
    fit=fixture();records=[dict(page='OWNr',locus=f'OWNr.P.{i}',start=i,text='aaaa aaab aaba',group='OWN',fold=0) for i in range(8)]
    texts=[r['text'] for r in records]
    observed=old.base.moments(records,texts,fit['stock'],False)
    counted=study.pairs.pair_counts(texts,fit['stock'],False)
    book={f'OWN{i:02}':dict(records=len(records),observed=observed,observed_pairs=counted,
        generation={mode:[dict(moments=observed,pairs=counted) for _ in range(19)] for mode in MODES}) for i in range(25)}
    for audit in (False,True):
        assessed=study.assess(book,0,audit,lambda:None)
        assert assessed['primary_support']['passes'] and assessed['primary_support']['records']==200
        assert assessed['primary']['status']=='EQUIVALENT'
        assert all(row['conditional_joint'] for row in assessed['generation'].values())
