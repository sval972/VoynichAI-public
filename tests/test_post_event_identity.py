from collections import Counter
from copy import deepcopy
from itertools import product
from math import exp,fsum,log
from random import Random
import numpy as np
import pytest
from tools import post_event_identity as model
from tools.gate_oracle_core import restore_fit
from tools.all_fit_near_study import state_snapshot
from tests.test_profile_factor_study import fixture,snapshot

def laws(audit=False):
    fit=fixture();rows,memory=snapshot(fit,audit)
    return fit,[model.make_law(row,memory,fit,4,audit,True) for row in rows[:2]]

def test_normalized_channels_shared_events_and_distinction_from_before_event_mix():
    words=[''.join(x) for x in product('ab',repeat=4)];tables=[];weights=[.2,.6,.2]
    for audit in (False,True):
        fit,ls=laws(audit);table=[]
        for law in ls:
            vector=[model.component_logs(law,w) for w in words]
            assert all(abs(fsum(exp(row[i]) for row in vector)-1)<1e-12 for i in range(3))
            for w,row in zip(words,vector):assert abs(row[0]-law.log_probability(w))<1e-12
            for u in (0,1):
                for r in (False,True):
                    positions=[j for j,w in enumerate(words) if (w not in fit['stock'])==bool(u) and (w in law.kernel.exact[u])==r]
                    masses=[fsum(exp(vector[j][i]) for j in positions) for i in range(3)]
                    assert max(masses)-min(masses)<1e-12
            # Supply the SAMEchosen weights to the old before-event architecture.
            law.weights=tuple(weights)
            new=[fsum(a*exp(row[i]) for i,a in enumerate(weights)) for row in vector]
            old=[exp(law.log_probability(w,True)) for w in words]
            table.append(vector)
            if law is ls[1]:assert fsum(abs(a-b) for a,b in zip(new,old))>1e-4
        tables.append(table)
    assert np.allclose(tables[0],tables[1],atol=1e-12,rtol=0,equal_nan=True)

def test_actual_sampler_matches_distribution_and_paired_audit_paths():
    fit,ls=laws();other,auditlaws=laws(True);weights=[.2,.6,.2];seed=2241013
    words=[''.join(x) for x in product('ab',repeat=4)];expected=[fsum(p*exp(model.log_mixture(model.component_logs(law,w),weights)) for p,law in zip(fit['mixture_prior'],ls)) for w in words]
    rng=Random(seed);audit_rng=Random(seed);counts=Counter()
    for _ in range(2000):
        p=model.draw_single(rng.choices(ls,weights=fit['mixture_prior'],k=1)[0],weights,rng)
        a=model.draw_single(audit_rng.choices(auditlaws,weights=fit['mixture_prior'],k=1)[0],weights,audit_rng)
        assert p==a;counts[p[0]]+=1
    assert .5*fsum(abs(counts[w]/2000-prob) for w,prob in zip(words,expected))<.1

def test_fixed_map_friendly_fresh_and_edited_teachers_no_oracle_information():
    fit,ls=laws();words=[''.join(x) for x in product('ab',repeat=4)]
    vectors=[model.profile_component_logs(ls,fit['mixture_prior'],w) for w in words]
    gains=[]
    for teacher in ([1.,0.,0.],[.02,.96,.02]):
        truth=[exp(model.log_mixture(v,teacher)) for v in vectors]
        assert abs(fsum(truth)-1)<1e-12
        fitted=model.fit_weights([dict(weight=10000*p) for p in truth],vectors,'TWO_SCALE')
        assert len(fitted['trace'])==13 and min(fitted['weights'])>0 and abs(fsum(fitted['weights'])-1)<1e-12
        assert all(b['objective']>=a['objective']-1e-7 for a,b in zip(fitted['trace'],fitted['trace'][1:]))
        gains.append(fsum(p*(model.log_mixture(v,fitted['weights'])-v[0])/log(2) for p,v in zip(truth,vectors)))
    assert gains[0]<=1e-12 and gains[1]>.01

def test_missing_category_family_cannot_be_fixed_by_identity_weights():
    fit,ls=laws();words=[''.join(x) for x in product('ab',repeat=4)]
    vectors=[model.profile_component_logs(ls,fit['mixture_prior'],w) for w in words]
    uf=[fsum(exp(v[i]) for w,v in zip(words,vectors) if w not in fit['stock']) for i in range(3)]
    assert max(uf)-min(uf)<1e-12 and min(uf)>.02
    # A hypothetical all-familiar teacher has zeroUF: ALLoperation mixtures
    # miss its category fraction, regardless of a favorable spelling score.

def test_forced_empty_edit_and_exact_channels_fallback_without_losing_mass():
    fit=fixture();rows,memory=model.old.histories(fit,False,True)
    for row in rows:row.observe_word('aaaa')
    memory.observe('aaaa',True);law=model.make_law(rows[0],memory,fit,4,False,True)
    words=[''.join(x) for x in product('ab',repeat=4)]
    assert all(abs(fsum(exp(model.component_logs(law,w)[i]) for w in words)-1)<1e-12 for i in range(3))
    for weights in ([0.,1.,0.],[0.,0.,1.]):
        rng=Random(2241023);fallbacks=0
        for _ in range(200):
            word,u,seen,op,fallback=model.draw_single(law,weights,rng)
            assert (word not in fit['stock'])==bool(u) and (word in law.kernel.exact[u])==bool(seen);fallbacks+=int(fallback)
        assert fallbacks>0

def records():
    return [dict(page='OWN'+str(g)+'r',group='OWN'+str(g),locus='OWN'+str(g)+'r.'+str(i),text='aaaa aaba abba bbbb aaab baaa abba aaba') for g in range(6) for i in range(5)]

def test_reserve_only_fitting_scores_and_all_three_generation_adapters():
    fit=fixture();raw=records();fitted=[];results=[]
    for audit in (False,True):
        work=restore_fit(state_snapshot({'X':{0:fit}})['X']['0'],audit)
        before=state_snapshot({'X':{0:work}});f=model.reserve_fit(raw,work,audit)
        assert f['status']=='FINITE_12_UPDATE_MAP' and f['support']['groups']==6 and f['support']['words']==240
        assert f['weights_scale_per_group']==1000 and f['dirichlet_parameters']==[2,2,2]
        ledger,delta=model.forecast(raw[:2],work,f['weights'],audit)
        assert len(ledger)==16 and delta<1e-12 and before==state_snapshot({'X':{0:work}})
        supplied=[dict(page=r['page'],locus=r['locus'],widths=list(map(len,r['text'].split(' ')))) for r in raw[:2]]
        draws={m:model.draw(supplied,work,f['weights'],m,2241033,audit) for m in model.MODELS}
        assert all([list(map(len,t.split(' '))) for t in d['texts']]==[r['widths'] for r in supplied] for d in draws.values())
        assert before==state_snapshot({'X':{0:work}});fitted.append(f);results.append((ledger,draws))
    assert np.max(abs(np.array(fitted[0]['weights'])-fitted[1]['weights']))<1e-12
    assert results[0][1]==results[1][1]
    bad=deepcopy(supplied);bad[0]['text']='ACTUAL_TARGET'
    with pytest.raises(AssertionError):model.draw(bad,fit,[.2,.6,.2],model.MODELS[2],1)
    assert model.reserve_fit(raw[:1],fit)['status']=='UNASSESSABLE_RESERVE'

def test_local_order_count_distinguishes_same_inventory_and_allpair_counts():
    from tools import post_event_assessment as a
    records=[dict(page='OWNr',locus='OWNr.1',text='aaaa aaab bbbb bbba')]
    left=a.moments(records,['aaaa aaab bbbb bbba'],frozenset(),False)
    right=a.moments(records,['aaaa bbbb aaab bbba'],frozenset(),True)
    assert left[:8]==right[:8] and left[8]==right[8]==3 and left[9]==2 and right[9]==0
    assert a.rates(left)[-1]==2/3 and a.rates(right)[-1]==0

def test_joint_five_diagnostics_and_predictive_retention_all_four_branches():
    from tools import post_event_assessment as a
    from tools.profile_cell_runner import compare
    counted=[12,100,30,300,5,10,200,4,88,3]
    book={'OWN'+str(i):dict(records=12,observed=counted,words=[dict(unfamiliar=j<30,scores=[-5.,-4.,-3.9]) for j in range(100)],generation={m:[dict(moments=list(counted)) for _ in range(19)] for m in model.MODELS}) for i in range(20)}
    p=a.assess(book);q=a.assess(book,True);assert compare(p,q)[0]<1e-12
    assert all(x['joint'] for x in p['generation'].values()) and p['forecasts']['FULL']['tests']['POST_FRESH']['status']=='POSITIVE'
    cells={str(i):deepcopy(p) for i in range(4)};assert a.verdict(cells)=='POST_EVENT_PREDICTIVE_AND_JOINT'
    cells['0']['generation']['POST_EVENT_IDENTITY']['joint']=False;assert a.verdict(cells)=='POST_EVENT_PREDICTIVE_ONLY'
    cells={str(i):deepcopy(p) for i in range(4)};cells['0']['forecasts']['FULL']['tests']['POST_FRESH']['status']='OPEN';assert a.verdict(cells)=='POST_EVENT_JOINT_WITHOUT_PREDICTIVE_GAIN'
    cells['0']['generation']['POST_EVENT_IDENTITY']['joint']=False;assert a.verdict(cells)=='POST_EVENT_NOT_RETAINED_BOTH_FAIL'
    cells['0']['support']['passes']=False;assert a.verdict(cells)=='UNASSESSABLE_POST_EVENT_COMPARISON'
    # Same oldfourmetrics, wrong consecutive-near ordering: no jointpass.
    bad=deepcopy(book)
    for r in bad.values():
        for d in r['generation']['POST_EVENT_IDENTITY']:d['moments'][9]=0
    fail=a.generation_assessment(bad)
    assert all(t['passes'] for k,t in fail['generation']['POST_EVENT_IDENTITY']['tests'].items() if k!='CONSECUTIVE_WORD_NEAR')
    assert not fail['generation']['POST_EVENT_IDENTITY']['joint']

def test_new_dispatch_source_order_guards_and_terminal_phase_refusal():
    from tools import post_event_runner as runner
    spec=dict(owned=False,status='FROZEN_READY',id='E9999',out='results/E9999',sources=runner.SOURCES.copy(),source_order=list(runner.SOURCES),bindings={},role=runner.ROLE)
    assert runner.validate(spec,False)[0]==runner.SOURCES
    assert list(runner.SOURCES)==['results/E2240/producer.json.gz','results/E2240/producer_models.json.gz']
    bad=deepcopy(spec);bad['source_order'].reverse()
    with pytest.raises(AssertionError):runner.validate(bad,False)
    bad=deepcopy(spec);bad['sources']['results/E2239/producer.json.gz']='a'*64
    with pytest.raises(AssertionError):runner.validate(bad,False)
    with pytest.raises(AssertionError):runner.phase_permission('producer',None,True)
    with pytest.raises(AssertionError):runner.phase_permission('auditor','FAILED',False)
    from tools.post_event_assessment import moments
    with pytest.raises(AssertionError):moments(records()[:2],['aaaa'],frozenset())


@pytest.mark.parametrize('audit',[False,True])
@pytest.mark.parametrize('label,gains,expected',[
    ('MEAN_FAIL',[-.03]*20,False),
    ('DELETION_FAIL',[-.021]*19+[.05],False),
    ('INTERVAL_FAIL',[-.10]*10+[.08]*10,False),
    ('POSITIVE',[.1]*20,True),
    ('UNSUPPORTED',[.1]*5,False)])
def test_all_noninferiority_delivery_branches_are_native_booleans(audit,label,gains,expected):
    import json
    from tools import post_event_assessment as a
    counted=[12,100,30,300,5,10,200,4,88,3]
    book={'OWN'+str(i):dict(records=12,observed=counted,words=[dict(unfamiliar=j<30,scores=[-5.,-4.,-4.+gain]) for j in range(100)],generation={m:[dict(moments=list(counted)) for _ in range(19)] for m in model.MODELS}) for i,gain in enumerate(gains)}
    result=a.assess(book,audit)
    json.dumps(result,allow_nan=False)
    for panel in ('FULL','UNFAMILIAR','FAMILIAR'):
        flag=result['forecasts'][panel]['noninferior_at_point02']
        assert type(flag) is bool and flag is expected
    t=result['forecasts']['UNFAMILIAR']['tests']['POST_FRESH']
    if label=='DELETION_FAIL':assert t['mean']>-.02+1e-9 and t['deletion'][0]<=-.02+1e-9
    if label=='INTERVAL_FAIL':assert min(t['mean'],t['deletion'][0])>-.02+1e-9 and t['range'][0]<=-.02+1e-9
