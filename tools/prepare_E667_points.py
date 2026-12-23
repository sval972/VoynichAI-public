from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E667_'+n+'.json')['bindings'])
p=load('data/metadata/E667_preregistration.json');out=Path('results/E667/v1/INPUT');out.mkdir(parents=True,exist_ok=False)
base=next(c for c in load('results/E666/v1/INPUT/cases_without_paired_labels.json') if c['case_id']==p['selected_successful_case']);B=base['omission_budget'];assert B==2021 and base['control_id']=='C1' and base['max_expansion']==1
points=[dict(point_id=('M' if delta<0 else 'P')+f'{abs(delta):03}',delta=delta,omission_budget=B+delta,linked_reference=delta==0) for delta in p['deltas']];assert all(r['omission_budget']>=0 for r in points)
reference=dict(transfer_path='results/E666/v1/TRANSFER/cases/C1_K16_DESIGN_ONLY_COUNT_ONLY.jsonl.gz',scores_path='results/E666/v1/PREDICTIONS/scores_by_case_role_surface_and_novelty.json',case_id=base['case_id'],budget=B)
dump(out/'points_without_answers.json',dict(base_case=base,points=points,linked_reference=reference,exact_budget_is_oracle_control_information=True,no_new_clues_or_source=True))
print(dict(new_points=7,linked_points=1))

