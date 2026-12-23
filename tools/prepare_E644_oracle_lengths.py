from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read
for n in ['preregistration','input_freeze','blind_code_freeze','blind_output_freeze']:verify_bindings(load('data/metadata/E644_'+n+'.json')['bindings'])
check_guard('E644_INDEPENDENT_BLIND_CALIBRATION_AUDIT');assert load('results/E644/v1/BLIND/independent_blind_audit.json')['all_complete'];models=read('results/E644/v1/INPUT/models_without_answers.jsonl.gz');truth={t['case_id']:t for t in load('results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json')};rows=[]
for c in models:
    lengths=truth[c['case_id']]['unit_lengths'];assert len(lengths)==len(c['spec']['unit_inventory']) and all(type(v) is int and v in [1,2] for v in lengths);rows.append(dict(case_id=c['case_id'],spec=c['spec'],unit_lengths=lengths))
out=Path('results/E644/v1/ORACLE_INPUT');out.mkdir(exist_ok=False);savegz(out/'models_with_lengths_only.jsonl.gz',rows);dump(out/'summary.json',dict(status='READY',models=32,worker_fields=['case_id','spec','unit_lengths'],teacher_key_values_or_intended_group_words_in_pack=False,blind_results_not_passed=True,root_construction_exposure_disclosed=True))
