from copy import deepcopy
from math import log
import pytest
from src.statistics.factored_word_rows import FactoredPrior,compile_stock
from src.statistics.productive_profile_state import productive_prior
from src.statistics.shared_vocabulary_reuse import MutationIndex
from tools.productive_profile_study import forecast,draw,verdict
from tools.internal_template_runner import compare
from tools.productive_profile_runner import validate_sources,NATIVE_SOURCES


def fixture():
    alphabet=tuple('ab ');p=FactoredPrior(['aa ab bb ','ba aa '],alphabet)
    stock=frozenset(('aa','bb'))
    return dict(prior=p,profiles=[productive_prior(p,[t]) for t in ('aa aa ab ','bb bb ba ')],
                mixture_prior=[.4,.6],stock=stock,compiled=compile_stock(stock,alphabet),
                light_index=MutationIndex(stock,alphabet),vocabulary_offset=.4,
                return_offsets=[.7,-.3],substitution_weights=[.5,.25,.25])


def test_forecast_sampler_actual_kernels_and_target_label_noninput():
    fit=fixture();records=[dict(page='OWN0r',locus='OWN0r.P.1',text='aa ab bb'),
                          dict(page='OWN0r',locus='OWN0r.P.2',text='bb ba aa')]
    p=forecast(records,fit,False,lambda:None);a=forecast(records,fit,True,lambda:None)
    assert compare(p,a)[0]<1e-12
    poisoned=deepcopy(records)
    for r in poisoned:r['query_Currier']='CHANGED_NEVER_READ'
    assert forecast(poisoned,fit,False,lambda:None)==p
    for row in (0,3):
        assert abs(p[row]['scores'][0]-p[row]['scores'][1])<1e-12
    assert max(abs(p[0]['scores'][j]-p[0]['scores'][0]) for j in (1,2))<1e-12
    supplied=[dict(page=r['page'],locus=r['locus'],widths=[2,2,2]) for r in records]
    for mode in ('WORD_RESET','RECORD','PAGE'):
        for seed in range(19):
            x=draw(supplied,fit,mode,seed,False,lambda:None)
            y=draw(supplied,fit,mode,seed,True,lambda:None)
            assert x==y
            assert all(len(w)==2 for text in x for w in text.split())
    bad=deepcopy(supplied);bad[0]['text']='TARGET_POISON'
    with pytest.raises(AssertionError):draw(bad,fit,'PAGE',1,False,lambda:None)


def view(status='OPEN',winner_joint=False):
    names=('PAGE_RECORD','PAGE_WORD','RECORD_WORD','PAGE_BASE','RECORD_BASE','WORD_BASE')
    return dict(support_passes=True,assessment=dict(
        forecasts={p:dict(support=dict(passes=True),tests={n:dict(status=status) for n in names}) for p in ('FULL','UNFAMILIAR')},
        generation={n:dict(conditional_joint=winner_joint) for n in ('PAGE','RECORD','WORD_RESET')}))


def test_scientific_outcomes_and_conjunctions():
    assert verdict({})=='UNASSESSABLE_PRODUCTIVE_PROFILE_CLASSES'
    views={'ZL_EVA':view(),'IT_EVA':view()}
    assert verdict(views)=='OPEN_OR_MIXED_PRODUCTIVE_PROFILE_STATE'
    for v in views.values():
        for p in ('FULL','UNFAMILIAR'):v['assessment']['forecasts'][p]['tests']['PAGE_RECORD']['status']='EQUIVALENT'
    assert verdict(views)=='PERSISTENCE_WITHIN_PRACTICAL_BAND'
    views={'ZL_EVA':view('POSITIVE'),'IT_EVA':view('POSITIVE')}
    assert verdict(views)=='PAGE_PREDICTIVE_ONLY'
    for v in views.values():v['assessment']['generation']['PAGE']['conditional_joint']=True
    assert verdict(views)=='PAGE_PREDICTIVE_AND_CONDITIONAL_JOINT'
    views['IT_EVA']['assessment']['forecasts']['UNFAMILIAR']['tests']['PAGE_RECORD']['status']='OPEN'
    assert verdict(views)=='OPEN_OR_MIXED_PRODUCTIVE_PROFILE_STATE'
    views['IT_EVA']['assessment']['forecasts']['FULL']['support']['passes']=False
    assert verdict(views)=='UNASSESSABLE_PRODUCTIVE_PROFILE_FORECASTS'


def test_dispatch_keeps_native_sources_out_of_owned_and_old_sources_closed():
    cls='results/preparation/20261121_profile_hurdle/classgroup_definition.json'
    spec=dict(owned=False,status='FROZEN_READY',id='E2235',sources=NATIVE_SOURCES.copy(),
              out='results/E2235',source_role='DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE',
              bindings={cls:'812017be416b09d4f54c3eb675991635c5cc97ba5087a236af699e9d64f38c30'},
              class_definition=cls)
    assert validate_sources(spec,False)[0]==NATIVE_SOURCES
    wrong=deepcopy(spec);wrong['sources']={'results/E2233/producer.json.gz':'OLD','results/E2233/producer_models.json.gz':'OLD'}
    with pytest.raises(AssertionError):validate_sources(wrong,False)
    wrong=deepcopy(spec);wrong['bindings'][cls]='WRONG'
    with pytest.raises(AssertionError):validate_sources(wrong,False)
    wrong=deepcopy(spec);wrong['owned']=True;wrong['status']='OWNED_FROZEN'
    wrong['source_role']='OWNED_INVENTED_PRODUCTIVE_PROFILE_HURDLE'
    wrong['owned_root']='results/preparation/20261121_profile_hurdle/owned/invented'
    wrong['layout']=wrong['owned_root']+'/layout.json';wrong['out']=wrong['owned_root']+'/study'
    with pytest.raises(AssertionError):validate_sources(wrong,True)
