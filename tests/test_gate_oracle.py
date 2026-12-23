from collections import Counter
from copy import deepcopy
from itertools import product
from math import exp,fsum,log
import numpy as np
import pytest
from tools import gate_oracle_core as core
from tools import gate_oracle_study as study
from tools.all_fit_near_study import state_snapshot
from tests.test_profile_factor_study import fixture,snapshot

def weights():return [[log(.4),log(.6)]]*3+[[0.]]

def test_exact_model_roundtrip_and_ordinary_forecast_reproduction():
    fit=fixture();saved=state_snapshot({'ZL_EVA':{0:fit}})['ZL_EVA']['0']
    records=[dict(page='OWN0r',group='OWN0',locus='OWN0r.1',text='aaaa aaba aaaa bbbb'),dict(page='OWN0r',group='OWN0',locus='OWN0r.2',text='abba aabb bbbb aa')]
    original=core.qualified.forecast(records,fit,False,lambda:None)
    for audit in (False,True):
        restored=core.restore_fit(saved,audit)
        assert state_snapshot({'ZL_EVA':{0:restored}})['ZL_EVA']['0']==saved
        ledger,denoms,errors,calls=study.forecast(records,restored,audit,lambda:None)
        assert denoms==original[1] and calls>0 and len(ledger)==len(original[0])
        for w,old in zip(ledger,original[0]):
            assert (w[0],w[1],w[2],w[4])==(old['locus'],old['position'],old['width'],old['observed'])
            assert np.max(abs(np.array(w[5])-np.array(old['expected'])))<1e-12
            assert len(w[6])==4 and all(len(x)==4 for x in w[6]) and all(x[3]==w[3]//2 for x in w[6])
        assert errors['maximum_total_expectation_identity_error']<1e-12 and errors['maximum_category_normalization_error']<1e-12
        assert state_snapshot({'ZL_EVA':{0:restored}})['ZL_EVA']['0']==saved
    bad=deepcopy(saved);bad['prior']['triple_totals'][0][0]+=1
    with pytest.raises(AssertionError):core.restore_fit(bad)
    bad=deepcopy(saved);bad['stock'].append('OUTSIDE_ALPHABET')
    with pytest.raises(AssertionError):core.restore_fit(bad)

def test_actual_component_category_masses_and_conditionals_against_complete_wordspace():
    fit=fixture();rows,memory=snapshot(fit);laws=[core.qualified.old.reused.make_baseline(r,memory,fit,4,False) for r in rows]
    donors=Counter(['aaaa','aaba','aaaa']);previous=Counter(['bbbb','abba'])
    results=[]
    for audit in (False,True):
        component,nums,classes,pools,calls=core.component_table(laws,donors,previous,4,tuple('ab'),audit)
        ordinary,conditional,masses,logmasses,positive,norm,identity=core.condition_table(component,nums,classes,weights())
        words=[''.join(x) for x in product('ab',repeat=4)]
        for mi,(indices,ws) in enumerate([((0,1),(.4,.6)),((0,1),(.4,.6)),((0,1),(.4,.6)),((2,),(1.,))]):
            probabilities=[fsum(p*exp(laws[i].log_probability(w)) for i,p in zip(indices,ws)) for w in words]
            assert abs(fsum(probabilities)-1)<1e-12
            for c in range(4):
                selected=[(w,p) for w,p in zip(words,probabilities) if 2*int(w not in fit['stock'])+int(w in pools[int(w not in fit['stock'])])==c]
                total=fsum(p for w,p in selected)
                assert abs(total-masses[mi,c])<1e-12
                if not total:continue
                near=fsum(p*sum(n for d,n in donors.items() if sum(a!=b for a,b in zip(d,w))==1) for w,p in selected)/total
                exact=fsum(p*donors[w] for w,p in selected)/total
                adjacent=fsum(p*previous[w] for w,p in selected)/total
                assert np.max(abs(np.array([near,exact,adjacent,c//2])-conditional[mi,c]))<1e-12
        assert norm<1e-12 and identity<1e-12
        results.append((component,nums,classes,ordinary,conditional,masses))
    for p,a in zip(*results):assert np.allclose(p,a,atol=1e-12,rtol=0,equal_nan=True)

def test_forced_zero_and_log_underflow_categories_are_distinguished():
    components=np.zeros((3,4));components[:,3]=1
    nums=np.full((3,4,3),-np.inf);nums[:,0,0]=-1001.
    classes=np.full((3,4),-np.inf);classes[:,0]=-1000.;classes[:,2]=0.
    ordinary,conditional,masses,logs,positive,norm,identity=core.condition_table(components,nums,classes,weights())
    assert masses[0,0]==0 and logs[0,0]==-1000 and positive[0,0]
    chosen,logmass=core.select_category(conditional,logs,positive,0)
    assert np.max(abs(chosen[:,0]-exp(-1)))<1e-12 and all(logmass==-1000)
    with pytest.raises(AssertionError):core.select_category(conditional,logs,positive,1)

def test_known_answer_gate_error_removed_and_identity_error_retained():
    # Two categories/two outcomes each. N=1 for outcomes0/3. Category masses
    # are the only misspecification in the first wrong law, identity in second.
    truth=np.array([.45,.05,.1,.4]);gate=np.array([.09,.01,.18,.72]);identity=np.array([.05,.45,.4,.1]);event=np.array([1.,0.,0.,1.])
    actual=float(truth@event);masses=[sum(truth[:2]),sum(truth[2:])]
    def oracle(p):return masses[0]*(p[:2]@event[:2])/sum(p[:2])+masses[1]*(p[2:]@event[2:])/sum(p[2:])
    assert actual-float(gate@event)>.02 and abs(actual-oracle(gate))<1e-12 and actual-oracle(identity)>.6
    a=np.array([.8,.1,.1,0]);b=np.array([.05,.05,.1,.8]);mixed=(a+b)/2
    correct=mixed[0]/sum(mixed[:2]);wrong=(a[0]/sum(a[:2])+b[0]/sum(b[:2]))/2
    assert abs(correct-wrong)>.1

def test_target_blind_table_and_bounded_memory_class_eviction():
    import inspect
    assert not {'word','target','category'}&set(inspect.signature(core.component_table).parameters)
    fit=fixture();rows,memory=core.qualified.old.histories(fit,False,True)
    for w in ['aaaa']+['b'*20]*30:
        for r in rows:r.observe_word(w)
        memory.observe(w,True)
    laws=[core.qualified.old.reused.make_baseline(r,memory,fit,4,False) for r in rows]
    assert 'aaaa' not in laws[0].kernel.exact[0] # ever-seen PAGE is not R
    _,_,_,pools,_=core.component_table(laws,Counter(),Counter(),4,tuple('ab'))
    assert 'aaaa' not in pools[0]

def panels(gap):
    return {f+'__'+o:{'OWN'+str(i):dict(records=12,observed=[4,1,0,10],oracle_expected=[[4-100*gap,1,0,10] for _ in range(4)],denominators=[100,100,200,100],same_width_pairs=50) for i in range(20)} for f in study.VIEWS for o in study.VIEWS}

def test_all_four_primary_outcomes_shared_inference_and_support():
    from tools.profile_cell_runner import compare
    for gap,answer in [(.02,'ORACLE_CATEGORY_NEAR_SHORTFALL'),(-.02,'ORACLE_CATEGORY_NEAR_OVERPREDICTION'),(0.,'ORACLE_CATEGORY_NEAR_WITHIN_MARGIN')]:
        p=study.assess(panels(gap));a=study.assess(panels(gap),True)
        assert compare(p,a)[0]<1e-12 and study.verdict(p)==study.verdict(a)==answer
        first=next(iter(p.values()))['tests']['WORD_RESET']['NEAR'];assert all(x['tests']['WORD_RESET']['NEAR']==first for x in p.values())
    x=panels(.02);next(iter(x.values()))['OWN0']['oracle_expected'][0][0]=100
    assert study.verdict(study.assess(x))=='OPEN_OR_MIXED_ORACLE_CATEGORY_NEAR'
    x=panels(.02)
    for r in next(iter(x.values())).values():r['observed'][0]=0
    assert study.verdict(study.assess(x))=='UNASSESSABLE_ORACLE_CATEGORY_NEAR'

def test_complete_small_fixed_model_pipeline_and_output_checker(monkeypatch):
    from tools.gate_oracle_verify import check_aggregates
    from tools.profile_cell_runner import compare
    fit=fixture();fits={v:{f:deepcopy(fit) for f in range(5)} for v in study.VIEWS};models=state_snapshot(fits)
    frames={}
    for vi,v in enumerate(study.VIEWS):
        frames[v]=[dict(group='OWN'+str(g),page='OWN'+str(g)+'r',locus='OWN'+str(g)+'r.'+str(i),start=i,fold=g,text=('aaaa aaba abba bbbb' if (vi+i)%2 else 'bbbb bbab baab aaaa')) for g in range(5) for i in range(2)]
    split={'OWN'+str(g):dict(split='train',pages=['OWN'+str(g)+'r']) for g in range(5)};folds={'OWN'+str(g):g for g in range(5)}
    matched,disposition=study.common.match_locations(frames,split,folds)
    definitions={v:{str(f):{name:sorted({r['group'] for r in frames[v] if r['fold'] in fs}) for name,fs in [('fitting_groups',set(range(5))-{f,(f+1)%5}),('reserve_groups',{(f+1)%5}),('query_groups',{f})]} for f in range(5)} for v in study.VIEWS}
    sourcepanels={}
    for fv in study.VIEWS:
        for ov in study.VIEWS:
            sourcepanels[fv+'__'+ov]={}
            for g in sorted(folds):
                records=[r for r in frames[ov] if r['group']==g]
                words,denoms,_=core.qualified.forecast(records,fits[fv][folds[g]],False,lambda:None)
                sourcepanels[fv+'__'+ov][g]=dict(records=len(records),words=len(words),observed=[sum(w['observed'][k] for w in words) for k in range(4)],expected=[[fsum(w['expected'][m][k] for w in words) for k in range(4)] for m in range(4)],denominators=denoms,same_width_pairs=12)
    labels={g:None for g in folds};source_labels={v:labels for v in study.VIEWS}
    archive=dict(source_role='DERIVED_TRAIN_COMMON_CROSSED_PREFIX_NEAR',protected_access=False,global_parameters_unchanged_after_query=True,raw_frames_preserved=True,new_generations=0,original_frames=frames,matching_disposition=disposition,matched_record_digests={v:core.qualified.old.base.digest(rs) for v,rs in matched.items()},fit_definitions=definitions,common_labels=labels,source_labels=source_labels,panels=sourcepanels,common_groups=sorted(folds))
    packet=dict(role='FROZEN_COMMON_TRAIN_MODEL_DEFINITION',protected_data_in_model_definitions=False,globals_sealed_before_any_query_forecast=True,original_full_TRAIN_frames=frames,matching_disposition=disposition,models=models,definitions=definitions,common_labels=labels,source_labels=source_labels)
    # Full-size geometry is the ONLY stub in this source-free miniature. The
    # final owned run must use the strict2257/17676 check without patching.
    monkeypatch.setattr(study,'validate_geometry',lambda *args:None)
    results=[]
    for audit in (False,True):
        events=[]
        def seal(x):assert x==packet;events.append('SEALED')
        def checkpoint(x):events.append(x['stage'])
        result=study.evaluate(archive,packet,split,folds,True,audit,lambda:None,checkpoint,seal)
        assert events[0]=='SEALED' and result['ordinary_source_maximum_delta']<1e-12
        rebuilt,totals=check_aggregates(result,packet,dict(split=split,folds=folds))
        assert compare(rebuilt,result['assessment'])[0]<1e-12 and all(t['records']==10 and t['words']==40 and t['groups']==5 for t in totals.values())
        assert result['outcome']=='UNASSESSABLE_ORACLE_CATEGORY_NEAR';results.append(result)
    assert compare(*results)[0]<1e-10
    bad=deepcopy(results[0]);next(iter(next(iter(bad['panels'].values())).values()))['word_ledger'][0][3]^=1
    with pytest.raises(AssertionError,match='category ledger'):check_aggregates(bad,packet,dict(split=split,folds=folds))
    bad=deepcopy(results[0]);next(iter(next(iter(bad['panels'].values())).values()))['oracle_expected'][0][0]+=.01
    with pytest.raises(AssertionError):check_aggregates(bad,packet,dict(split=split,folds=folds))

def test_frozen_dispatch_excludes_original_scopes_and_refuses_reversed_inputs():
    from tools import gate_oracle_runner as runner
    spec=dict(owned=False,status='FROZEN_READY',id='E9999',out='results/E9999',sources=runner.SOURCES.copy(),source_order=list(runner.SOURCES),bindings={},role=runner.ROLE)
    assert runner.validate(spec,False)[0]==runner.SOURCES
    bad=deepcopy(spec);bad['source_order'].reverse()
    with pytest.raises(AssertionError):runner.validate(bad,False)
    bad=deepcopy(spec);bad['sources']['results/E2238/producer.json.gz']='a'*64
    with pytest.raises(AssertionError):runner.validate(bad,False)
    with pytest.raises(AssertionError):runner.phase_permission('producer',None,True)
