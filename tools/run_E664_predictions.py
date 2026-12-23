from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.observed_crib_recovery import read_with_partial
for n in ['preregistration','preparation_code_freeze','extension_freeze']:verify_bindings(load('data/metadata/E664_'+n+'.json')['bindings'])
check_guard('E664_INDEPENDENT_MEDICAL_EXTENSION_AUDIT');assert load('results/E664/v1/EXTENSION/independent_extension_audit.json')['all_complete']
p=load('data/metadata/E664_preregistration.json');out=Path('results/E664/v1/PREDICTIONS');out.mkdir(exist_ok=False);(out/'cases').mkdir()
probes=read('results/E662/v1/CONTROLS/WORKER_INPUT/probes.jsonl.gz');future={cid:[r for r in probes if r['control_id']==cid and 30000<=r['source_sequence_index']<40000] for cid in ['C1','C2','C4']}
paths=[];ledger=[];start=time.monotonic()
for path in load('results/E664/v1/EXTENSION/summary.json')['case_paths']:
    if Path(p['stop_marker']).exists() or time.monotonic()-start>=p['phase_seconds']:break
    d=load(path);c=d['case'];r=d['result'];available=r['status'] in ['COMPLETE_WITNESS','PROPAGATION_STALLED'];rows=[]
    for name,bindings in [('SEED',c['seed_bindings']),('EXTENDED',r['final_bindings'] if available else None)]:
        reason=None if name=='SEED' or available else r['status']
        for probe in future[c['control_id']]:
            variants=[('CANONICAL',probe['canonical_units'])]
            if probe['status']=='DEFINED' and probe['single_units']!=probe['canonical_units']:variants.append(('SINGLE_SURFACE_ALIAS',probe['single_units']))
            for surface,units in variants:
                rows.append(dict(case_id=c['case_id'],source_sequence_index=probe['source_sequence_index'],mapper=name,surface=surface,map_unavailable_reason=reason,result=read_with_partial(units,bindings,probe['status']=='DEFINED')))
    target=out/'cases'/(c['case_id']+'.jsonl.gz');savegz(target,rows);paths.append(target.as_posix());ledger.append(dict(case_id=c['case_id'],extension_status=r['status'],records=len(rows),path=target.as_posix()))
    assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<=p['max_artifact_bytes']
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(paths)==12 else 'PHASE_CENSORED',cases=len(paths),case_ledger=ledger,prediction_paths=paths,records=sum(x['records'] for x in ledger),seconds=time.monotonic()-start,no_future_word_labels_or_teacher_values_read=True));print(dict(cases=len(paths),records=sum(x['records'] for x in ledger)))

