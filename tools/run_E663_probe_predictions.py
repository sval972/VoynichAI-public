from pathlib import Path
import sys,time,gzip,json,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.observed_crib_recovery import read_with_partial
for n in ['preregistration','code_freeze','recovery_freeze']:verify_bindings(load('data/metadata/E663_'+n+'.json')['bindings'])
check_guard('E663_INDEPENDENT_RECOVERY_AUDIT');assert load('results/E663/v1/RECOVERY/independent_recovery_audit.json')['all_complete']
p=load('data/metadata/E663_preregistration.json');out=Path('results/E663/v1/PREDICTIONS');out.mkdir(exist_ok=False);(out/'queries').mkdir()
probes=read('results/E662/v1/CONTROLS/WORKER_INPUT/probes.jsonl.gz');bycontrol={cid:[r for r in probes if r['control_id']==cid] for cid in ['C1','C2','C4']};paths=[];ledger=[];start=time.monotonic()
for source in load('results/E663/v1/RECOVERY/summary.json')['query_paths']:
    if Path(p['stop_marker']).exists() or time.monotonic()-start>=p['phase_seconds']:break
    d=load(source);q=d['query'];r=d['result'];qid=q['query_id']
    if not q['ready']:ledger.append(dict(query_id=qid,status='NOTREADY',path=None));continue
    results=[];maps=[('FIRST_MAP',r['first_map']),('COMMON_OBSERVED',r['common_observed_bindings'])]
    for name,bindings in maps:
        reason=None
        if bindings is None:reason='CENSORED_COMMON_NOT_AVAILABLE' if name=='COMMON_OBSERVED' and r['status']=='CENSORED' else 'NO_RETURNED_KEY'
        for probe in bycontrol[q['control_id']]:
            variants=[('CANONICAL',probe['canonical_units'])]
            if probe['status']=='DEFINED' and probe['canonical_units']!=probe['single_units']:variants.append(('SINGLE_SURFACE_ALIAS',probe['single_units']))
            for variant,units in variants:
                reading=read_with_partial(units,bindings,probe['status']=='DEFINED')
                results.append(dict(query_id=qid,control_id=q['control_id'],source_sequence_index=probe['source_sequence_index'],mapper=name,surface=variant,map_unavailable_reason=reason,result=reading))
    target=out/'queries'/(qid+'.jsonl.gz');savegz(target,results);paths.append(target.as_posix());ledger.append(dict(query_id=qid,status='PREDICTIONS_FROZEN_PENDING_SCORE',path=target.as_posix(),records=len(results)))
    assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<=p['max_artifact_bytes']
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(ledger)==21 else 'PHASE_CENSORED',query_ledger=ledger,prediction_paths=paths,records=sum(c.get('records',0) for c in ledger),seconds=time.monotonic()-start,teacher_and_probe_plaintext_not_loaded=True,no_score_before_prediction_freeze=True));print(dict(queries=len(ledger),records=sum(c.get('records',0) for c in ledger)))

