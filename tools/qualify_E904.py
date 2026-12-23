from pathlib import Path
import sys
import math
import copy
import itertools
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools import E904_producer as p
from tools import E904_reference as q
from tools.E904_io import read,write,local
from tools.E904_pipeline import child
root='results/E904/v1/qualification'
local(root).mkdir(parents=True,exist_ok=False)
rank_cases=[]
def ranking(name,labels,scores,truth,expected_accepted=None,expected_selected=None,ready=True,cutoff=1e-7):
    got=[]
    for f in [p.rank,q.rank]:
        try:
            result=f(labels,scores,truth,cutoff)
        except (ValueError,TypeError):
            result=None
        assert (result is not None) is ready,name
        if ready:
            assert result['accepted'] is expected_accepted and result['selected_label']==expected_selected,name
        got.append(result)
    assert got[0]==got[1],name
    rank_cases.append(dict(name=name,ready=ready,expected_accepted=expected_accepted,expected_selected=expected_selected))
ranking('known_correct',[1,2,3],[0.75,0.25,0.0],1,True,1)
ranking('unknown_accepted',[1,2,3],[0.75,0.25,0.0],9,True,1)
ranking('exact_tie',[1,2,3],[0.5,0.5,0.0],1,False,None)
ranking('exact_margin_boundary',[1,2,3],[1e-7,0.0,-1.0],1,False,1)
ranking('adjacent_above_boundary',[1,2,3],[math.nextafter(1e-7,math.inf),0.0,-1.0],1,True,1)
ranking('adjacent_below_boundary',[1,2,3],[math.nextafter(1e-7,0.0),0.0,-1.0],1,False,1)
ranking('signed_zero_tie',[1,2,3],[-0.0,0.0,-0.5],1,False,None)
for permutation in itertools.permutations(range(3)):
    labels=[1,2,3];scores=[0.75,0.25,0.0]
    ranking('paired_permutation_'+''.join(map(str,permutation)),[labels[i] for i in permutation],[scores[i] for i in permutation],1,True,1)
for name,labels,scores,truth,cut in [
    ('too_few',[1],[0.5],1,1e-7),('mismatch',[1,2],[0.5],1,1e-7),
    ('duplicate',[1,1],[0.5,0.0],1,1e-7),('bool_label',[True,2],[0.5,0.0],1,1e-7),
    ('bool_truth',[1,2],[0.5,0.0],True,1e-7),('bool_score',[1,2],[True,0.0],1,1e-7),
    ('NaN',[1,2],[math.nan,0.0],1,1e-7),('Inf',[1,2],[math.inf,0.0],1,1e-7),
    ('range',[1,2],[1.1,0.0],1,1e-7),('bool_cut',[1,2],[0.5,0.0],1,False),
    ('NaN_cut',[1,2],[0.5,0.0],1,math.nan)]:
    ranking(name,labels,scores,truth,ready=False,cutoff=cut)
grid_cases=0
for values in itertools.product([-0.5,0.0,0.5],repeat=4):
    cases=[dict(case_id='c'+str(i),rank=dict(truth_in_menu=i<2,max_cosine=z,margin=z)) for i,z in enumerate(values)]
    oracle=any(all(z>t for z in values[:2]) and all(z<=t for z in values[2:])
        for t in [-0.75,-0.5,-0.25,0.0,0.25,0.5,0.75])
    for metric in ['max_cosine','margin']:
        a,b=p.separation(cases,metric),q.separation(cases,metric)
        assert a==b and a['retaining_all_known_rejecting_all_unknown_threshold_exists'] is oracle
    grid_cases+=1
labels=[361,362,363,364]
rows=[]
for condition in ['RAW','MASKED']:
    for plate in labels:
        scores=[]
        others=iter([0.0,0.25,0.5])
        for label in labels:
            scores.append(0.75 if label==plate else next(others))
        rows.append(dict(recipe='PRIMARY',condition=condition,plate=plate,scores=scores,
            unique=True,correct=True,top1_plate=plate))
old=dict(value=dict(evaluation_complete=True,technical_ready=True,
    baseline=dict(worker_checks=[dict(F64=dict(rows=copy.deepcopy(rows)+[dict(excluded_secondary_not_for_analysis=True)]*18)) for _ in range(2)])))
config=dict(design=dict(plate_order=labels),primary_margin=1e-7)
expected=p.analyze(old,config)
assert expected==q.analyze(old,config)
assert expected['prediction_pass'] and all(r['counts']['known_correct']==24 and r['counts']['unknown_accepted']==8 for r in expected['roles'])
assert all(r['confidence_gaps'][0]['gap']==0.25 and r['confidence_gaps'][1]['gap']==0.0 for r in expected['roles'])
invalid=[]
for name,mutate in [
    ('bad_primary_metadata',lambda x:x['value']['baseline']['worker_checks'][0]['F64']['rows'][0].update(plate=362)),
    ('untrusted_positive_flags',lambda x:x['value']['baseline']['worker_checks'][0]['F64']['rows'][0].update(scores=[0.25]*4)),
    ('wrong_role_count',lambda x:x['value']['baseline'].update(worker_checks=[]))]:
    doc=copy.deepcopy(old);mutate(doc)
    for fn in [p.analyze,q.analyze]:
        try:
            fn(doc,config)
        except (ValueError,TypeError,KeyError):
            pass
        else:
            raise AssertionError(name)
    invalid.append(name)
write(root+'/owned_valid.json',dict(source_document=old,configuration=config))
bad=copy.deepcopy(old)
bad['value']['baseline']['worker_checks'][0]['F64']['rows'][0]['scores']=[0.0]
write(root+'/owned_invalid.json',dict(source_document=bad,configuration=config))
activation=[]
for role in ['producer','reference']:
    for mode,expected_status in [('valid','DERIVATION_COMPLETE'),('invalid','NOT_READY')]:
        destination=root+'/'+role+'_'+mode+'.json'
        result=child('tools/E904_worker.py',[role,'fixture',root+'/owned_'+mode+'.json',destination],20,
            root+'/'+role+'_'+mode+'_process')
        assert result['returncode']==0 and not result['timed_out'] and result['reaped']
        assert read(destination)['status']==expected_status
        activation.append(dict(role=role,fixture=mode,status=expected_status,process=result))
assert read(root+'/producer_valid.json')['result']==read(root+'/reference_valid.json')['result']
controller=[]
for mode,timeout in [('success',3),('failure',3),('timeout',0.1)]:
    result=child('tools/E904_owned_child.py',[mode],timeout,root+'/controller_'+mode)
    assert result['reaped'] and result['timed_out'] is (mode=='timeout')
    if mode!='timeout':
        assert result['returncode']==(0 if mode=='success' else 7)
    controller.append(result)
write('results/E904/v1/qualification.json',dict(status='PASS',rank_cases=rank_cases,
    exhaustive_owned_confidence_grids=grid_cases,confidence_metrics_per_grid=2,
    synthetic_role_cases=32,source_contract_refusals=invalid,full_fresh_process_activation=activation,
    controller=controller,real_retained_score_analysis=False,owned_synthetic_only=True))
print('E904 owned ranking/boundary/permutation/separability and fresh-entry/process qualification PASS.')
