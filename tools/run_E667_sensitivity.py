from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.bounded_lexical_omissions import extend_with_omissions
for n in ['preregistration','code_freeze','input_freeze']:verify_bindings(load('data/metadata/E667_'+n+'.json')['bindings'])
check_guard('E667_INDEPENDENT_BUDGET_INPUT_AUDIT');assert load('results/E667/v1/INPUT/independent_input_audit.json')['all_complete']
p=load('data/metadata/E667_preregistration.json');input=load('results/E667/v1/INPUT/points_without_answers.json');base=input['base_case'];words=[r['units'] for r in read(base['learning_path'])];dictionary=load(base['dictionary_path'])
out=Path('results/E667/v1/TRANSFER');out.mkdir(exist_ok=False);(out/'points').mkdir();paths=[];counts=collections.Counter();start=time.monotonic()
for point in input['points']:
    if Path(p['stop_marker']).exists() or time.monotonic()-start>=p['phase_seconds']:break
    if point['linked_reference']:
        d=dict(point=point,linked_reference=True,reference_path=input['linked_reference']['transfer_path'],no_new_inference=True)
    else:
        r=extend_with_omissions(words,dictionary,base['unit_inventory'],base['alphabet'],base['max_expansion'],base['seed_bindings'],point['omission_budget'],max_checks=p['max_checks'],max_word_steps=p['max_word_steps'],max_rounds=p['max_rounds'])
        d=dict(point=point,linked_reference=False,result=r,no_teacher_or_probe_meanings_loaded=True);counts[r['status']]+=1
        print(dict(point=point['point_id'],B=point['omission_budget'],status=r['status'],final_units=len(r['final_bindings']),checks=r['candidate_membership_checks']),flush=True)
    target=out/'points'/(point['point_id']+'.jsonl.gz');savegz(target,[d]);paths.append(target.as_posix())
    assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<=p['max_artifact_bytes']
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(paths)==8 else 'PHASE_CENSORED',point_paths=paths,records=len(paths),new_case_counts=dict(counts),linked_reference_not_rerun=True,seconds=time.monotonic()-start));print(dict(records=len(paths),new_counts=dict(counts)))

