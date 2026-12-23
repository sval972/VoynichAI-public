from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.observed_crib_recovery import read_with_partial
for n in ['preregistration','code_freeze','transfer_freeze']:verify_bindings(load('data/metadata/E667_'+n+'.json')['bindings'])
check_guard('E667_INDEPENDENT_SENSITIVITY_AUDIT');assert load('results/E667/v1/TRANSFER/independent_sensitivity_audit.json')['all_complete']
p=load('data/metadata/E667_preregistration.json');inp=load('results/E667/v1/INPUT/points_without_answers.json');base=inp['base_case'];out=Path('results/E667/v1/PREDICTIONS');out.mkdir(exist_ok=False);(out/'points').mkdir()
future=[r for r in read('results/E662/v1/CONTROLS/WORKER_INPUT/probes.jsonl.gz') if r['control_id']=='C1' and 30000<=r['source_sequence_index']<40000];assert len(future)==10000 and all(r['canonical_units']==r['single_units'] for r in future)
ledger=[];paths=[];start=time.monotonic()
for path in load('results/E667/v1/TRANSFER/summary.json')['point_paths']:
    if Path(p['stop_marker']).exists() or time.monotonic()-start>=p['phase_seconds']:break
    d,=read(path);point=d['point']
    if d['linked_reference']:
        ledger.append(dict(point_id=point['point_id'],linked_reference=True,path=None,reference_scores=inp['linked_reference']['scores_path']));continue
    r=d['result'];available=r['status'] in ['COMPLETE_WITNESS','PROPAGATION_STALLED'];rows=[]
    for mapper,bindings in [('SEED',base['seed_bindings']),('LEARNED',r['final_bindings'] if available else None)]:
        reason=None if mapper=='SEED' or available else r['status']
        for probe in future:rows.append(dict(point_id=point['point_id'],source_sequence_index=probe['source_sequence_index'],mapper=mapper,map_unavailable_reason=reason,result=read_with_partial(probe['canonical_units'],bindings,probe['status']=='DEFINED')))
    target=out/'points'/(point['point_id']+'.jsonl.gz');savegz(target,rows);paths.append(target.as_posix());ledger.append(dict(point_id=point['point_id'],linked_reference=False,path=target.as_posix(),records=len(rows)))
    assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<=p['max_artifact_bytes']
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(ledger)==8 else 'PHASE_CENSORED',point_ledger=ledger,prediction_paths=paths,new_prediction_records=sum(x.get('records',0) for x in ledger),linked_scores_not_recomputed=True,seconds=time.monotonic()-start,no_future_meanings_or_teacher_values_read=True));print(dict(new_records=sum(x.get('records',0) for x in ledger)))

