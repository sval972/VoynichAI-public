from pathlib import Path
import sys,collections,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','recovery_freeze','predictions_freeze']:verify_bindings(load('data/metadata/E663_'+n+'.json')['bindings'])
check_guard('E663_MEDICAL_LATER_WORD_PREDICTIONS')
out=Path('results/E663/v1/PREDICTIONS');s=load(out/'summary.json');assert s['status']=='COMPLETE_EXECUTION' and len(s['query_ledger'])==21
recoveries=[load(p) for p in load('results/E663/v1/RECOVERY/summary.json')['query_paths']]
probes=read('results/E662/v1/CONTROLS/WORKER_INPUT/probes.jsonl.gz');bycontrol={cid:[r for r in probes if r['control_id']==cid] for cid in ['C1','C2','C4']}
answers={(r['control_id'],r['source_sequence_index']):r for r in read('results/E662/v1/CONTROLS/TRUTH_ONLY/probe_answers.jsonl.gz')}
allrows=[];total=0;notready=[];start=time.monotonic();p2predicted=0
for c,entry in zip(recoveries,s['query_ledger'],strict=True):
    q=c['query'];qid=q['query_id'];r=c['result'];assert entry['query_id']==qid
    if not q['ready']:assert entry['status']=='NOTREADY' and entry['path'] is None;notready.append(qid);continue
    rows=read(entry['path']);cursor=0;counts=collections.defaultdict(collections.Counter);typeoutcomes=collections.defaultdict(dict)
    for mapper,bindings in [('FIRST_MAP',r['first_map']),('COMMON_OBSERVED',r['common_observed_bindings'])]:
        key=None if bindings is None else dict(bindings)
        reason=None if key is not None else 'CENSORED_COMMON_NOT_AVAILABLE' if mapper=='COMMON_OBSERVED' and r['status']=='CENSORED' else 'NO_RETURNED_KEY'
        for probe in bycontrol[q['control_id']]:
            answer=answers[q['control_id'],probe['source_sequence_index']];variants=[('CANONICAL',probe['canonical_units'])]
            if probe['status']=='DEFINED' and probe['canonical_units']!=probe['single_units']:variants.append(('SINGLE_SURFACE_ALIAS',probe['single_units']))
            for surface,units in variants:
                saved=rows[cursor];cursor+=1
                if probe['status']!='DEFINED':expected=dict(status='TEACHER_UNDEFINED',prediction=None,missing_units=None)
                elif key is None:expected=dict(status='MAP_UNAVAILABLE',prediction=None,missing_units=None)
                else:
                    absent=sorted({u for u in units if u not in key})
                    expected=dict(status='ABSTAIN_UNASSIGNED' if absent else 'PREDICTED',prediction=None if absent else ''.join(key[u] for u in units),missing_units=absent)
                assert saved==dict(query_id=qid,control_id=q['control_id'],source_sequence_index=probe['source_sequence_index'],mapper=mapper,surface=surface,map_unavailable_reason=reason,result=expected)
                status=expected['status']
                if status=='PREDICTED':status='EXACT' if expected['prediction']==answer['word'] else 'WRONG'
                if mapper=='COMMON_OBSERVED' and q['kind']=='CORRECT':
                    assert status!='WRONG'
                    if status=='EXACT':p2predicted+=1
                group=(mapper,surface,answer['type_role']);counts[group][status]+=1
                signature=(status,expected['prediction'],None if expected['missing_units'] is None else tuple(expected['missing_units']))
                old=typeoutcomes[group].get(answer['word'])
                if old is not None:assert old==signature
                typeoutcomes[group][answer['word']]=signature
    assert cursor==len(rows)==entry['records'];total+=cursor
    for group,tc in sorted(counts.items()):
        outcomes=typeoutcomes[group];types=collections.Counter(x[0] for x in outcomes.values());predicted=tc['EXACT']+tc['WRONG'];typepred=types['EXACT']+types['WRONG']
        allrows.append(dict(query_id=qid,control_id=q['control_id'],kind=q['kind'],clues=q['clues'],recovery_status=r['status'],mapper=group[0],surface=group[1],source_type_role=group[2],token_status_counts=dict(tc),type_status_counts=dict(types),tokens=sum(tc.values()),types=len(outcomes),exact_fraction_of_all_tokens=tc['EXACT']/sum(tc.values()),exact_fraction_of_all_types=types['EXACT']/len(outcomes),exact_given_token_prediction=None if not predicted else tc['EXACT']/predicted,exact_given_type_prediction=None if not typepred else types['EXACT']/typepred))
    if time.monotonic()-start>600:raise TimeoutError('Prediction audit phase cap')
assert total==s['records'];p3={}
for cid in ['C1','C2','C4']:
    match=[r for r in allrows if r['query_id']==cid+'_K16' and r['mapper']=='FIRST_MAP' and r['surface']=='CANONICAL' and r['source_type_role']=='NEW_AFTER_DESIGN']
    assert len(match)==1;p3[cid]='PASS' if match[0]['token_status_counts'].get('EXACT',0)>0 else 'FAIL'
dump(out/'scores_by_query_role_and_surface.json',dict(all_complete=True,rows=allrows,no_independent_holdout_or_pooled_causal_comparison=True,not_ready_queries=notready))
dump(out/'independent_prediction_audit.json',dict(all_complete=True,status='pass_all_literal_probe_readings_and_separate_source_roles',query_ledger=21,not_ready_queries=notready,prediction_records_verified=total,P2_common_observed_correct_clues_zero_wrong='PASS',P2_common_observed_exact_records=p2predicted,P3_first_K16_new_after_design=p3,P4_unassigned_abstention='PASS',no_producer_or_recovery_import=True,scores_only_after_prediction_freeze=True,seconds=time.monotonic()-start));print(dict(records=total,P3=p3,common_exact=p2predicted))

