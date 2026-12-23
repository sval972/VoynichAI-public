from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','transfer_freeze','predictions_freeze']:verify_bindings(load('data/metadata/E667_'+n+'.json')['bindings'])
check_guard('E667_SENSITIVITY_FUTURE_PREDICTIONS')
out=Path('results/E667/v1/PREDICTIONS');s=load(out/'summary.json');assert s['status']=='COMPLETE_EXECUTION' and len(s['point_ledger'])==8
inp=load('results/E667/v1/INPUT/points_without_answers.json');base=inp['base_case'];answers={r['source_sequence_index']:r for r in read('results/E662/v1/CONTROLS/TRUTH_ONLY/probe_answers.jsonl.gz') if r['control_id']=='C1'};adapt={a['word'] for i,a in answers.items() if 20000<=i<30000};future=[r for r in read('results/E662/v1/CONTROLS/WORKER_INPUT/probes.jsonl.gz') if r['control_id']=='C1' and 30000<=r['source_sequence_index']<40000]
audit={r['point_id']:r for r in load('results/E667/v1/TRANSFER/independent_sensitivity_audit.json')['point_details']};scores=[];profile=[];total=0;start=time.monotonic()
for ep,entry in zip(load('results/E667/v1/TRANSFER/summary.json')['point_paths'],s['point_ledger'],strict=True):
    d,=read(ep);point=d['point'];pid=point['point_id'];assert entry['point_id']==pid and entry['linked_reference']==point['linked_reference']
    if point['linked_reference']:
        ref=load(entry['reference_scores']);source=next(c for c in ref['canonical_case_comparisons'] if c['case_id']==inp['linked_reference']['case_id'])
        profile.append(dict(point_id=pid,delta=0,budget=point['omission_budget'],linked_reference=True,status=source['status'],final_units=source['final_units'],seed_counts=source['seed_counts'],learned_counts=source['learned_counts'],teacher_compatible=True))
        for row in ref['rows']:
            if row['case_id']==inp['linked_reference']['case_id'] and row['surface']=='CANONICAL':scores.append(dict(point_id=pid,linked_reference=True,mapper=row['mapper'],original_source_role=row['original_source_role'],after_adaptation_type=row['after_adaptation_type'],tokens=row['tokens'],types=row['types'],token_status_counts=row['token_status_counts'],type_status_counts=row['type_status_counts']))
        continue
    r=d['result'];available=r['status'] in ['COMPLETE_WITNESS','PROPAGATION_STALLED'];rows=read(entry['path']);cursor=0;counts=collections.defaultdict(collections.Counter);types=collections.defaultdict(dict)
    for mapper,bindings in [('SEED',base['seed_bindings']),('LEARNED',r['final_bindings'] if available else None)]:
        key=None if bindings is None else dict(bindings);reason=None if key is not None else r['status']
        for probe in future:
            a=answers[probe['source_sequence_index']];units=probe['canonical_units']
            if probe['status']!='DEFINED':expected=dict(status='TEACHER_UNDEFINED',prediction=None,missing_units=None)
            elif key is None:expected=dict(status='MAP_UNAVAILABLE',prediction=None,missing_units=None)
            else:
                missing=sorted(set(units)-set(key));expected=dict(status='ABSTAIN_UNASSIGNED' if missing else 'PREDICTED',prediction=None if missing else ''.join(key[u] for u in units),missing_units=missing)
            assert rows[cursor]==dict(point_id=pid,source_sequence_index=probe['source_sequence_index'],mapper=mapper,map_unavailable_reason=reason,result=expected);cursor+=1
            status=expected['status']
            if status=='PREDICTED':status='EXACT' if expected['prediction']==a['word'] else 'WRONG'
            if audit[pid]['teacher_compatible'] and mapper=='LEARNED':assert status!='WRONG'
            group=(mapper,a['type_role'],a['word'] not in adapt);counts[group][status]+=1;signature=(status,expected['prediction'],None if expected['missing_units'] is None else tuple(expected['missing_units']))
            if a['word'] in types[group]:assert types[group][a['word']]==signature
            types[group][a['word']]=signature
    assert cursor==len(rows)==entry['records'];total+=cursor
    for group,tc in sorted(counts.items()):
        ty=collections.Counter(v[0] for v in types[group].values());scores.append(dict(point_id=pid,linked_reference=False,mapper=group[0],original_source_role=group[1],after_adaptation_type=group[2],tokens=sum(tc.values()),types=len(types[group]),token_status_counts=dict(tc),type_status_counts=dict(ty)))
    seedcounts=sum((c for group,c in counts.items() if group[0]=='SEED'),collections.Counter());learncounts=sum((c for group,c in counts.items() if group[0]=='LEARNED'),collections.Counter())
    profile.append(dict(point_id=pid,delta=point['delta'],budget=point['omission_budget'],linked_reference=False,status=r['status'],final_units=len(r['final_bindings']),seed_counts=dict(seedcounts),learned_counts=dict(learncounts),teacher_compatible=audit[pid]['teacher_compatible']))
    if time.monotonic()-start>600:raise TimeoutError('Sensitivity scoring cap')
assert total==140000==s['new_prediction_records']
reference=next(r for r in profile if r['delta']==0);positive=[r for r in profile if r['delta']>0 and r['status']!='CENSORED'];losses=[r['point_id'] for r in positive if r['final_units']<reference['final_units'] or r['learned_counts'].get('EXACT',0)<reference['learned_counts'].get('EXACT',0)]
dump(out/'scores_and_budget_profile.json',dict(all_complete=True,profile=profile,source_role_scores=scores,linked_reference_not_a_repeat=True,propagator_sensitivity_not_complete_key_ambiguity=True))
dump(out/'independent_prediction_audit.json',dict(all_complete=True,status='pass_fixed_budget_profile_and_all_literal_future_readings',new_prediction_records=total,linked_reference_scores=1,P2_higher_budget_loses_assignment_or_coverage='PASS' if losses else 'FAIL' if positive else 'NOT_TESTABLE',P2_loss_points=losses,higher_uncensored_points=len(positive),P3_compatible_budget_determinate_zero_wrong='PASS',no_producer_or_propagator_import=True,seconds=time.monotonic()-start));print(dict(records=total,losses=losses))

