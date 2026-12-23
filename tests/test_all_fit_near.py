from copy import deepcopy
from math import fsum
import json
import numpy as np
import pytest
from tools import all_fit_near_scope as scope
from tools import all_fit_near_study as study
from tests.test_profile_factor_study import fixture

def grant_fixture():
    return dict(sources=scope.SOURCES.copy(),groups=list(scope.GROUPS),pages=[g+s for g in scope.GROUPS for s in ('r','v')],
        per_study_maximum=dict(producer_passes_per_file=1,auditor_passes_per_file=1),
        human_instruction='Authorize this test and matching routine tests within this boundary',
        question_item_id='["request_user_input_async","call_828326b94a45486ca6bc6be23a564925",0]',requires_documented_frozen_routine_test=True,
        no_expansion_of_sources_roles_or_external_actions=True,no_raw_images_STA_other_VAL_FINAL_provider_TEST=True,old_scopes_and_failures_unchanged=True)

def test_exact_standing_scope_refuses_every_expansion_and_reply_substitution():
    grant=grant_fixture();application={k:deepcopy(grant[k]) for k in ('sources','groups','pages')}
    application.update(passes_per_file=dict(producer=1,auditor=1),role=scope.TAG,independent_confirmation=False)
    assert scope.authority(application,grant)
    for field,value in (('groups',grant['groups']+['f57']),('pages',grant['pages']+['f57r']),
        ('passes_per_file',dict(producer=2,auditor=1)),('sources',dict(grant['sources'],STA='FORBIDDEN')),('independent_confirmation',True)):
        bad=deepcopy(application);bad[field]=value
        with pytest.raises(AssertionError):scope.authority(bad,grant)
    bad=deepcopy(grant);bad['question_item_id']='NEW_INVENTED_REPLY'
    with pytest.raises(AssertionError):scope.authority(application,bad)

def raw_fixture(group='ownedval'):
    rows=[]
    for index,word in enumerate(('q','aaaa'),1):
        rows.append(dict(source_index=1,locus=group+'r.1',index=index,page=group+'r',group=group,
            base=[] if word=='q' else list(word),role='UNUSED',q=word=='q',y='UNUSED',excluded=word=='q',analysis_role='validation'))
    return b''.join((json.dumps(x,separators=(',',':'))+'\n').encode() for x in rows)

def test_core_projections_preserve_q_only_and_reject_outside_before_spelling():
    grant=dict(groups=['ownedval'],pages=['ownedvalr','ownedvalv']);split={'ownedval':dict(split='validation',pages=grant['pages'])}
    p,pc=scope.project_records(raw_fixture(),grant,split);a,ac=scope.project_records(raw_fixture(),grant,split,True)
    assert p==a and pc==ac and p[0]['text']=='q aaaa' and pc['words']==2 and pc['retained_q_only_words']==1
    # The malformed body must never reach spelling JSON parsing outside the scope.
    bad=raw_fixture('outside').replace(b'"base":[]',b'"base":INVALID',1)
    with pytest.raises(ValueError,match='Outside exact'):scope.project_records(bad,grant,split)
    with pytest.raises(AssertionError):scope.project_records(bad,grant,split,True)
    badsplit=deepcopy(split);badsplit['ownedval']['split']='train'
    with pytest.raises(ValueError):scope.project_records(raw_fixture(),grant,badsplit)

def test_actual_forecasts_all_fits_do_not_mutate_globals_or_emit_query_words():
    fit=fixture();fits={v:{i:deepcopy(fit) for i in range(5)} for v in scope.VIEWS}
    grant=dict(groups=['ownedval'],pages=['ownedvalr','ownedvalv'])
    records={v:[dict(locus='ownedvalr.1',group='ownedval',page='ownedvalr',source_index=1,text='aaaa aaba aaaa bbbb')]
        for v in scope.VIEWS}
    before=study.state_snapshot(fits)
    p=study.project_queries(records,fits,grant,False,lambda:None,lambda x:None)
    a=study.project_queries(records,fits,grant,True,lambda:None,lambda x:None)
    assert before==study.state_snapshot(fits) and p['outcome']=='REUSED_UNASSESSABLE_ALL_FIT_NEAR_SUPPORT'
    for key,book in p['panels'].items():
        assert book['ownedval']['observed']==a['panels'][key]['ownedval']['observed']
        assert np.max(abs(np.array(book['ownedval']['expected'])-a['panels'][key]['ownedval']['expected']))<1e-12
    raw=json.dumps(p)
    for word in ('aaaa','aaba','bbbb'):assert word not in raw
    assert not any(k in raw for k in ('"text"','"tail"','"base"','"scores"'))
    # A global parameter alteration is visible in the post-query seal.
    fits['ZL_EVA'][0]['vocabulary_offset']+=.01
    assert before!=study.state_snapshot(fits)

def panels_fixture(gap=.02):
    groups=['ownedval'+str(i) for i in range(17)];panels={}
    for v in scope.VIEWS:
        for fold in range(5):
            panels[v+'/fit'+str(fold)]={g:dict(records=12,words=100,observed=[4,1,0,10],
                expected=[[4-100*gap,1,0,10] for _ in range(4)],denominators=[100,100,200,100],same_width_pairs=50) for g in groups}
    return panels,dict(groups=groups)

def test_supported_all_ten_decisions_and_shared_group_inference():
    for gap,answer in ((.02,'REUSED_ALL_FIT_NEAR_SHORTFALL_TRANSPORTED'),(-.02,'REUSED_ALL_FIT_NEAR_OVERPREDICTION'),(0.,'REUSED_ALL_FIT_NEAR_WITHIN_MARGIN')):
        panels,grant=panels_fixture(gap);p=study.assess(panels,grant);a=study.assess(panels,grant,True)
        assert study.verdict(p)==answer and p==a
        first=next(iter(p.values()))['tests']['WORD_RESET']['NEAR']
        assert all(z['tests']['WORD_RESET']['NEAR']==first for z in p.values())
    panels,grant=panels_fixture();panels['IT_EVA/fit4']['ownedval0']['expected'][0][0]=100.
    assert study.verdict(study.assess(panels,grant))=='REUSED_OPEN_OR_MIXED_ALL_FIT_NEAR_CALIBRATION'
    panels,grant=panels_fixture()
    for row in panels['ZL_EVA/fit0'].values():row['observed'][0]=0
    assert study.verdict(study.assess(panels,grant))=='REUSED_UNASSESSABLE_ALL_FIT_NEAR_SUPPORT'

def test_seal_before_query_once_per_view_and_failure_retires_admissions():
    from tools.all_fit_near_runner import QueryGate,phase_permission
    gate=QueryGate()
    with pytest.raises(AssertionError):gate.admit('ZL_EVA')
    with pytest.raises(AssertionError):gate.seal('NOT_A_HASH')
    gate.seal('a'*64)
    with pytest.raises(AssertionError):gate.seal('b'*64)
    gate.admit('ZL_EVA')
    with pytest.raises(AssertionError):gate.admit('ZL_EVA')
    with pytest.raises(AssertionError):gate.admit('STA')
    gate.admit('IT_EVA')
    assert phase_permission('producer',None,False) and phase_permission('auditor','COMPLETE',False)
    for phase,parent,failure in (('auditor',None,False),('auditor','FAILED',False),('producer',None,True),('auditor','COMPLETE',True)):
        with pytest.raises(AssertionError):phase_permission(phase,parent,failure)

def test_independent_aggregate_checker_refuses_fit_dependent_actual_near_counts():
    from tools.all_fit_near_verify import check_aggregates
    panels,grant=panels_fixture();assessment=study.assess(panels,grant)
    data=dict(role=scope.TAG,independent_confirmation=False,query_spellings_in_output=False,global_parameters_unchanged_after_query=True,
        global_model_parameters_changed=0,new_fit_parameters=0,new_generations=0,group_roster=grant['groups'],panels=panels,
        assessment=assessment,outcome=study.verdict(assessment),all_ten_stronger_lower_beyond_margin=True,
        query_coverage={v:dict(records=204,words=1700) for v in scope.VIEWS},
        validation_projection={v:dict(records=204,words=1700,role=scope.TAG) for v in scope.VIEWS})
    rebuilt,totals=check_aggregates(data,grant);assert rebuilt==assessment and totals['ZL_EVA']['observed_near_pairs']==68
    bad=deepcopy(data);bad['panels']['ZL_EVA/fit4']['ownedval0']['observed'][0]+=1
    with pytest.raises(AssertionError):check_aggregates(bad,grant)

def test_new_dispatch_refuses_scope_alias_and_source_expansion():
    from tools.all_fit_near_runner import validate,TRAIN,GRANT
    spec=dict(owned=False,status='FROZEN_READY',id='E999999',out='results/E999999',train_sources=TRAIN.copy(),
        train_source_order=list(TRAIN),
        query_sources={v:dict(path=next(p for p in scope.SOURCES if '/'+v+'/' in p),sha256=next(h for p,h in scope.SOURCES.items() if '/'+v+'/' in p)) for v in scope.VIEWS},
        grant=GRANT,role=scope.TAG,independent_confirmation=False,authority_application='data/metadata/TEST_APPLICATION.json',
        bindings={GRANT:'BOUND','data/metadata/TEST_APPLICATION.json':'BOUND'})
    assert validate(spec,False)[0]==TRAIN
    bad=deepcopy(spec);bad['query_sources']['STA']=bad['query_sources']['ZL_EVA']
    with pytest.raises(AssertionError):validate(bad,False)
    bad=deepcopy(spec);bad['train_source_order'].reverse()
    with pytest.raises(AssertionError):validate(bad,False)
    bad=deepcopy(spec);bad['query_sources']['IT_EVA']=bad['query_sources']['ZL_EVA']
    with pytest.raises(AssertionError):validate(bad,False)
    bad=deepcopy(spec);bad['train_sources']['results/E2237/producer.json.gz']='OLD_SCOPE'
    with pytest.raises(AssertionError):validate(bad,False)

def test_complete_invented_projection_volume_and_preserved_generator_body():
    import ast
    from pathlib import Path
    from tools.prepare_all_fit_near_owned import fake_rows
    root=Path(__file__).resolve().parents[1]
    def body(path,name):
        tree=ast.parse((root/path).read_text(encoding='utf8'))
        node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
        return [ast.dump(x,include_attributes=False) for x in node.body]
    assert body('tools/prepare_all_fit_near_owned.py','fake_rows')==body('tools/E1678.py','fake_query')
    groups=['f'+str(400+i) for i in range(17)];grant=dict(groups=groups,pages=[g+s for g in groups for s in ('r','v')])
    split={g:dict(split='validation',pages=[g+'r',g+'v']) for g in groups}
    for view,expected in (('ZL_EVA',(307,2022)),('IT_EVA',(702,5130))):
        raw=b''.join((json.dumps(x,separators=(',',':'))+'\n').encode() for x in fake_rows(view,groups))
        p,pc=scope.project_records(raw,grant,split);a,ac=scope.project_records(raw,grant,split,True)
        assert p==a and pc==ac and (pc['records'],pc['words'])==expected and len(pc['groups'])==17 and len(pc['pages'])==34
