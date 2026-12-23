from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','input_freeze']:verify_bindings(load('data/metadata/E667_'+n+'.json')['bindings'])
check_guard('E667_BUDGET_POINT_PREPARATION');out=Path('results/E667/v1/INPUT')
p=load('data/metadata/E667_preregistration.json');d=load(out/'points_without_answers.json');base=next(c for c in load('results/E666/v1/INPUT/cases_without_paired_labels.json') if c['case_id']==p['selected_successful_case'])
expected=[dict(point_id=('M' if delta<0 else 'P')+f'{abs(delta):03}',delta=delta,omission_budget=base['omission_budget']+delta,linked_reference=delta==0) for delta in p['deltas']]
assert d['base_case']==base and d['points']==expected and len(expected)==8 and sum(x['linked_reference'] for x in expected)==1
ref=d['linked_reference'];r,=read(ref['transfer_path']);assert r['case']==base and r['result']['status']=='COMPLETE_WITNESS' and len(r['result']['final_bindings'])==36 and ref['budget']==base['omission_budget']==2021
assert d['no_new_clues_or_source'] and base['lexical_constraint_word_ids']==list(range(3886)) and len(base['seed_bindings'])==23 and len(base['unit_inventory'])==36 and base['max_expansion']==1
dump(out/'independent_input_audit.json',dict(all_complete=True,status='pass_exact_fixed_budget_grid_and_unchanged_successful_reference',new_cases=7,linked_cases=1,adaptation_word_types=3886,no_new_method_or_teacher_binding=True));print(dict(points=8))

