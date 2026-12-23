import ast
from copy import deepcopy
from itertools import product
from pathlib import Path
import numpy as np
import pytest
from tools import common_near_study as study
from tools import common_near_calibration as calibration
from tests.test_profile_factor_study import fixture

def row(g,i,text,fold=0):return dict(group=g,page=g+'r',locus=g+'r.'+str(i),fold=fold,start=i,text=text)

def test_matching_conserves_unmatched_and_discordant_text_without_agreement_filter():
    frames={study.VIEWS[0]:[row('OWN0',1,'a a'),row('OWN0',2,'b b')],study.VIEWS[1]:[row('OWN0',1,'ab a'),row('OWN0',3,'a b')]}
    split={'OWN0':dict(split='train',pages=['OWN0r','OWN0v'])};folds={'OWN0':0}
    p=study.match_locations(frames,split,folds);a=study.match_locations(frames,split,folds,True)
    assert p==a and all(len(x)==1 for x in p[0].values()) and all(len(x)==2 for x in p[1].values())
    assert p[0][study.VIEWS[0]][0]['text']!=p[0][study.VIEWS[1]][0]['text']
    bad=deepcopy(frames);bad[study.VIEWS[0]]*=2
    with pytest.raises(AssertionError):study.match_locations(bad,split,folds)
    with pytest.raises(AssertionError):study.match_locations(frames,{'OWN0':dict(split='validation',pages=['OWN0r'])},folds)
    bad=deepcopy(frames);bad[study.VIEWS[1]][0]['fold']=1
    with pytest.raises(AssertionError):study.match_locations(bad,split,folds)

def test_class_provenance_unknown_and_conflicting_labels():
    packet={'profile_fits':{v:{'0':dict(fitting_class_groups={'A':['OWN0'],'B':[]})} for v in study.VIEWS}}
    assert study.consensus_classes(packet,['OWN0','OWN1'])[1]=={'OWN0':'A','OWN1':None}
    packet['profile_fits'][study.VIEWS[1]]['0']['fitting_class_groups']={'A':[],'B':['OWN0']}
    assert study.consensus_classes(packet,['OWN0'])[1]=={'OWN0':None}
    packet['profile_fits'][study.VIEWS[1]]['1']=dict(fitting_class_groups={'A':['OWN0'],'B':[]})
    with pytest.raises(AssertionError):study.consensus_classes(packet,['OWN0'])

def test_calibration_function_asts_unchanged():
    root=Path(__file__).resolve().parents[1]
    def node(path,fn):return next(x for x in ast.parse((root/path).read_text()).body if isinstance(x,ast.FunctionDef) and x.name==fn)
    for path,fn in [('tools/vocabulary_calibration.py','reserve_offset'),('tools/return_hurdle_study.py','reserve_fit')]:
        assert ast.dump(node(path,fn),include_attributes=False)==ast.dump(node('tools/common_near_calibration.py',fn),include_attributes=False)

def small_records():
    pool=[''.join(x) for x in product('ab',repeat=6)];rows=[];labels={}
    for gi in range(45):
        g='OWN'+str(gi);f=gi%5;labels[g]='A' if gi%2 else 'B';words=[w for i,w in enumerate(pool) if i%5==f]
        for ri in range(3):
            ws=['aa','bb']+[words[(gi+ri+j)%len(words)] for j in range(6)]
            rows.append(row(g,ri,' '.join(ws),f))
    return sorted(rows,key=lambda r:(r['page'],r['start'],r['locus'])),labels

def test_actual_common_refit_and_reserve_calibration_producer_auditor_and_exclusion():
    rows,labels=small_records();args=(rows,labels,0,tuple('ab '),[.5,.25,.25])
    fits=[];definitions=[]
    for audit in (False,True):
        fit,d=study.common_fit(*args,audit,calibration.reserve_offset,calibration.reserve_fit,lambda:None)
        assert fit is not None and d['status']=='FIT_READY'
        assert set(d['fitting_groups']).isdisjoint(d['query_groups']) and set(d['reserve_groups']).isdisjoint(d['query_groups'])
        assert d['vocabulary']['support']['passes'] and all(x['status']=='FINITE_OFFSET' for x in d['returns']['classes'].values())
        assert all(int(g[3:])%5 not in (0,1) for g in d['fitting_groups'])
        fits.append(fit);definitions.append(d)
    for key in ('mixture_prior_exact','fitting_groups','reserve_groups','query_groups','fitting_records_sha256','reserve_records_sha256','stock_sha256'):assert definitions[0][key]==definitions[1][key]
    assert abs(fits[0]['vocabulary_offset']-fits[1]['vocabulary_offset'])<1e-10
    assert np.max(abs(np.array(fits[0]['return_offsets'])-fits[1]['return_offsets']))<1e-10
    for p,a in zip([fits[0]['prior']]+fits[0]['profiles'],[fits[1]['prior']]+fits[1]['profiles']):assert np.max(abs(p.p-a.p))<1e-12
    held=[r for r in rows if r['group']=='OWN0']
    p=study.cell_panel(held,{0:fits[0]},False,lambda:None,lambda x:None)
    a=study.cell_panel(held,{0:fits[1]},True,lambda:None,lambda x:None)
    assert p['OWN0']['observed']==a['OWN0']['observed'] and p['OWN0']['denominators']==a['OWN0']['denominators']
    assert np.max(abs(np.array(p['OWN0']['expected'])-a['OWN0']['expected']))<1e-10
    bad,detail=study.common_fit(rows[:1],labels,0,tuple('ab '),[.5,.25,.25],False,calibration.reserve_offset,calibration.reserve_fit,lambda:None)
    assert bad is None and detail['status']=='UNASSESSABLE_FIT_SUPPORT'

def test_hurdle_fresh_constructor_weights_inert_and_history_updates_unchanged():
    fit=fixture();records=[dict(group='OWN0',page='OWN0r',locus='OWN0r.1',fold=0,text='aaaa aaba aaaa bbbb')]
    before=deepcopy(fit['prior'].p)
    p=study.cell_panel(records,{0:fit},False,lambda:None,lambda x:None)
    varied=deepcopy(fit);varied['substitution_weights']=[.98,.01,.01]
    a=study.cell_panel(records,{0:varied},False,lambda:None,lambda x:None)
    assert p==a and np.array_equal(fit['prior'].p,before)

def panels(gap):
    groups=['OWN'+str(i) for i in range(20)]
    return {f+'__'+o:{g:dict(records=12,words=100,observed=[4,1,0,10],expected=[[4-100*gap,1,0,10] for _ in range(4)],denominators=[100,100,200,100],same_width_pairs=50) for g in groups} for f in study.VIEWS for o in study.VIEWS}

def test_four_cell_conjunction_shared_inference_and_all_outcome_branches():
    for gap,answer in [(.02,'COMMON_CROSSED_PREFIX_NEAR_SHORTFALL'),(-.02,'COMMON_CROSSED_PREFIX_NEAR_OVERPREDICTION'),(0.,'COMMON_CROSSED_PREFIX_NEAR_WITHIN_MARGIN')]:
        p=study.assess(panels(gap));a=study.assess(panels(gap),True)
        from tools.profile_cell_runner import compare
        assert compare(p,a)[0]<1e-12 and study.verdict(p)==study.verdict(a)==answer
        first=next(iter(p.values()))['tests']['WORD_RESET']['NEAR']
        assert all(r['tests']['WORD_RESET']['NEAR']==first for r in p.values())
    x=panels(.02);next(iter(x.values()))['OWN0']['expected'][0][0]=100
    assert study.verdict(study.assess(x))=='OPEN_OR_MIXED_COMMON_CROSSED_PREFIX_NEAR'
    x=panels(.02)
    for r in next(iter(x.values())).values():r['observed'][0]=0
    assert study.verdict(study.assess(x))=='UNASSESSABLE_COMMON_CROSSED_PREFIX_NEAR'

def test_complete_small_crossed_pipeline_and_output_checker_with_original_rebuild_stub(monkeypatch):
    from tools.common_near_verify import check_aggregates
    from tools.profile_cell_runner import compare
    rows,labels=small_records();other=deepcopy(rows)
    for r in other:r['text']=r['text'].translate(str.maketrans('ab','ba'))
    frames={study.VIEWS[0]:rows,study.VIEWS[1]:other};groups=sorted(labels)
    split={g:dict(split='train',pages=[g+'r',g+'v']) for g in groups};folds={g:int(g[3:])%5 for g in groups}
    packet=dict(original_models=dict(alphabet=list('ab '),views={v:{str(f):dict(substitution_weights=[.5,.25,.25]) for f in range(5)} for v in study.VIEWS}),profile_fits={v:{str(f):dict(fitting_class_groups={z:[g for g in groups if labels[g]==z and folds[g] not in (f,(f+1)%5)] for z in ('A','B')}) for f in range(5)} for v in study.VIEWS})
    archive=dict(source_role='DERIVED_TRAIN_PROFILE_POLICY_CAPACITY',protected_access=False,raw_frames_preserved=True,new_generation=False,forecasts_inherited_from_qualified_source=True,original_component_forecasts_recomputed=False,views={v:dict(frames=rs) for v,rs in frames.items()})
    # Only this source-free miniature bypasses full-original archive replay;
    # the final original-volume rehearsal must exercise the real reconstruction.
    monkeypatch.setattr(study.qualified.cells,'rebuild',lambda *args:(frames,{}))
    results=[];models=[]
    for audit in (False,True):
        events=[]
        def seal(x):models.append(x);events.append('SEALED')
        def progress(x):events.append(x['stage'])
        data=study.evaluate(archive,packet,split,folds,True,audit,lambda:None,progress,seal)
        assert events.index('SEALED')<events.index('CROSSED_QUERY_GROUP_COMPLETE')
        rebuilt,totals=check_aggregates(data,dict(split=split,folds=folds))
        assert compare(rebuilt,data['assessment'])[0]<1e-12 and len(data['panels'])==4
        assert all(x['records']==135 and x['words']==1080 and x['groups']==45 for x in totals.values())
        assert data['global_parameters_unchanged_after_query'] and data['outcome']=='UNASSESSABLE_COMMON_CROSSED_PREFIX_NEAR'
        results.append(data)
    assert compare(*results)[0]<1e-8 and compare(*models)[0]<1e-8
    bad=deepcopy(results[0]);bad['panels']['IT_EVA__ZL_EVA']['OWN0']['observed'][0]+=1
    with pytest.raises(AssertionError):check_aggregates(bad,dict(split=split,folds=folds))
    bad=deepcopy(results[0])
    for v in study.VIEWS:bad['panels'][v+'__ZL_EVA']['OWN0']['observed'][0]+=1
    with pytest.raises(AssertionError,match='literal matched'):check_aggregates(bad,dict(split=split,folds=folds))
    bad=deepcopy(results[0]);bad['fit_definitions']['IT_EVA']['0']['query_groups'].append('OWN2')
    with pytest.raises(AssertionError):check_aggregates(bad,dict(split=split,folds=folds))

def test_frozen_source_dispatch_order_refusals_and_phase_failure_retirement():
    from tools import common_near_runner as runner
    spec=dict(owned=False,status='FROZEN_READY',id='E9999',out='results/E9999',sources=runner.SOURCES.copy(),source_order=list(runner.SOURCES),bindings={},role=runner.ROLE)
    assert runner.validate(spec,False)[0]==runner.SOURCES
    bad=deepcopy(spec);bad['source_order'].reverse()
    with pytest.raises(AssertionError):runner.validate(bad,False)
    bad=deepcopy(spec);bad['sources']['results/E1111/v1/ZL_EVA/occurrences.jsonl.gz']='a'*64
    with pytest.raises(AssertionError):runner.validate(bad,False)
    assert runner.phase_permission('producer',None,False) and runner.phase_permission('auditor','COMPLETE',False)
    for phase,status,failed in [('producer',None,True),('auditor',None,False),('auditor','FAILED',False)]:
        with pytest.raises(AssertionError):runner.phase_permission(phase,status,failed)
