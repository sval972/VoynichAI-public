from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.observed_crib_recovery import recover_observed
for n in ['preregistration','code_freeze','input_freeze']:verify_bindings(load('data/metadata/E663_'+n+'.json')['bindings'])
check_guard('E663_INDEPENDENT_QUERY_INPUT_AUDIT');assert load('results/E663/v1/INPUT/independent_input_audit.json')['all_complete']
p=load('data/metadata/E663_preregistration.json');out=Path('results/E663/v1/RECOVERY');out.mkdir(exist_ok=False);(out/'queries').mkdir();start=time.monotonic();paths=[]
for q in load('results/E663/v1/INPUT/queries_without_answers.json'):
    if Path(p['stop_marker']).exists() or time.monotonic()-start>=p['phase_seconds']:break
    r=None
    if q['ready']:r=recover_observed([x['encoded_units'] for x in q['pairs']],[x['plaintext'] for x in q['pairs']],q['unit_inventory'],q['alphabet'],q['max_expansion'],max_nodes=p['max_nodes'],max_solutions=p['max_solutions'])
    target=out/'queries'/(q['query_id']+'.json');dump(target,dict(query=q,result=r,not_ready_reason=q['not_ready_reason'],fitting_inputs='selected word pairs and public inventory/alphabet only',teacher_and_probe_answers_not_loaded=True));paths.append(target.as_posix())
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(paths)==21 else 'PHASE_CENSORED',planned=21,records=len(paths),query_paths=paths,seconds=time.monotonic()-start,solver_censors_remain_censored=True,no_probe_prediction_or_teacher_audit_yet=True));print(dict(records=len(paths),seconds=time.monotonic()-start))

