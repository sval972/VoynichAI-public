from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','transfer_freeze','predictions_freeze']:verify_bindings(load('data/metadata/E666_'+n+'.json')['bindings'])
check_guard('E666_INFORMATION_ARM_FUTURE_PREDICTIONS')
out=Path('results/E666/v1/PREDICTIONS');s=load(out/'summary.json');assert s['status']=='COMPLETE_EXECUTION' and s['cases']==12
answers={(r['control_id'],r['source_sequence_index']):r for r in read('results/E662/v1/CONTROLS/TRUTH_ONLY/probe_answers.jsonl.gz')};adapt={cid:{r['word'] for (cc,i),r in answers.items() if cc==cid and 20000<=i<30000} for cid in ['C1','C2','C4']}
probes=read('results/E662/v1/CONTROLS/WORKER_INPUT/probes.jsonl.gz');future={cid:[r for r in probes if r['control_id']==cid and 30000<=r['source_sequence_index']<40000] for cid in ['C1','C2','C4']}
scores=[];comparisons=[];total=0;start=time.monotonic()
for ep,ledger in zip(load('results/E666/v1/TRANSFER/summary.json')['case_paths'],s['case_ledger'],strict=True):
    d,=read(ep);c=d['case'];r=d['result'];case=c['case_id'];cid=c['control_id'];assert ledger['case_id']==case and ledger['transfer_status']==r['status'];rows=read(ledger['path']);cursor=0;counts=collections.defaultdict(collections.Counter);typeout=collections.defaultdict(dict)
    available=r['status'] in ['COMPLETE_WITNESS','PROPAGATION_STALLED']
    for mapper,binding in [('SEED',c['seed_bindings']),('LEARNED',r['final_bindings'] if available else None)]:
        key=None if binding is None else dict(binding);reason=None if key is not None else r['status']
        for probe in future[cid]:
            a=answers[cid,probe['source_sequence_index']];variants=[('CANONICAL',probe['canonical_units'])]
            if probe['status']=='DEFINED' and probe['single_units']!=probe['canonical_units']:variants.append(('SINGLE_SURFACE_ALIAS',probe['single_units']))
            for surface,units in variants:
                if probe['status']!='DEFINED':expected=dict(status='TEACHER_UNDEFINED',prediction=None,missing_units=None)
                elif key is None:expected=dict(status='MAP_UNAVAILABLE',prediction=None,missing_units=None)
                else:
                    missing=sorted(set(units)-set(key));expected=dict(status='ABSTAIN_UNASSIGNED' if missing else 'PREDICTED',prediction=None if missing else ''.join(key[u] for u in units),missing_units=missing)
                assert rows[cursor]==dict(case_id=case,source_sequence_index=probe['source_sequence_index'],mapper=mapper,surface=surface,map_unavailable_reason=reason,result=expected);cursor+=1
                status=expected['status']
                if status=='PREDICTED':status='EXACT' if expected['prediction']==a['word'] else 'WRONG'
                assert status!='WRONG'
                group=(mapper,surface,a['type_role'],a['word'] not in adapt[cid]);counts[group][status]+=1;signature=(status,expected['prediction'],None if expected['missing_units'] is None else tuple(expected['missing_units']))
                if a['word'] in typeout[group]:assert typeout[group][a['word']]==signature
                typeout[group][a['word']]=signature
    assert cursor==len(rows)==ledger['records'];total+=cursor
    for group,cs in sorted(counts.items()):
        tc=collections.Counter(x[0] for x in typeout[group].values());scores.append(dict(case_id=case,base_case_id=c['base_case_id'],control_id=cid,seed_clues=c['seed_clues'],arm=c['arm'],transfer_status=r['status'],mapper=group[0],surface=group[1],original_source_role=group[2],after_adaptation_type=group[3],tokens=sum(cs.values()),types=len(typeout[group]),token_status_counts=dict(cs),type_status_counts=dict(tc)))
    base=sum((cs for group,cs in counts.items() if group[0]=='SEED' and group[1]=='CANONICAL'),collections.Counter());learned=sum((cs for group,cs in counts.items() if group[0]=='LEARNED' and group[1]=='CANONICAL'),collections.Counter())
    comparisons.append(dict(case_id=case,base_case_id=c['base_case_id'],arm=c['arm'],status=r['status'],seed_units=len(c['seed_bindings']),final_units=len(r['final_bindings']),seed_counts=dict(base),learned_counts=dict(learned)))
    if time.monotonic()-start>600:raise TimeoutError('Independent future prediction audit phase cap')
pairs=[];wins=[];untestable=[]
for baseid in sorted({c['base_case_id'] for c in comparisons}):
    x={c['arm']:c for c in comparisons if c['base_case_id']==baseid};count=x['COUNT_ONLY'];mask=x['MEMBERSHIP_ORACLE'];testable=all(c['status']!='CENSORED' for c in x.values())
    win=testable and mask['final_units']>count['final_units'] and mask['learned_counts'].get('EXACT',0)>count['learned_counts'].get('EXACT',0)
    pairs.append(dict(base_case_id=baseid,jointly_uncensored=testable,membership_more_units_and_exact_readings=win))
    if win:wins.append(baseid)
    if not testable:untestable.append(baseid)
assert total==s['records']
dump(out/'scores_by_case_role_surface_and_novelty.json',dict(all_complete=True,rows=scores,canonical_case_comparisons=comparisons,paired_information_comparisons=pairs,oracle_cues_not_native_evidence=True))
dump(out/'independent_prediction_audit.json',dict(all_complete=True,status='pass_all_oracle_information_arm_readings_and_censor_scopes',cases=12,prediction_records_verified=total,P2_membership_information_gain='PASS' if wins else 'NOT_ESTABLISHED' if untestable else 'FAIL',P2_winning_pairs=wins,untestable_censored_pairs=untestable,P3_determinate_readings_zero_wrong='PASS',oracle_interventions_explicit=True,no_producer_or_propagator_import=True,seconds=time.monotonic()-start));print(dict(cases=12,records=total,paired_wins=len(wins),censored_pairs=len(untestable)))

