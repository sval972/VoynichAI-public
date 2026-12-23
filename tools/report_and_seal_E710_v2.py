"""Additive archive-name collision repair; existing scientific artifacts unchanged."""
from pathlib import Path
from hashlib import sha256
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
b={}
for p in Path('data/metadata').glob('E710*.json'):
    d=load(p)
    if 'bindings' in d:b.update(d['bindings'])
verify_bindings(b);check_guard('E710_INDEPENDENT_SYNTHETIC_AUDIT');assert load('results/E710/retention_validation.json')['all_complete']
old=Path('logs/project_state_archives/PROJECT_STATE_pre_E710_completion.md');new=Path('logs/project_state_archives/PROJECT_STATE_pre_E710_state_refresh.md');assert old.is_file() and not new.exists();before=sha256(old.read_bytes()).hexdigest();old.rename(new);assert sha256(new.read_bytes()).hexdigest()==before
dump(Path('results/E710/seal_attempt_v1_archive_collision.json'),dict(error_type='FileExistsError',reason='Manual pre-refresh archive occupied helper automatic pre-completion archive path',original_script='tools/report_and_seal_E710.py',manual_snapshot_preserved_at=new.as_posix(),manual_snapshot_sha256=before,scientific_result_changed=False,current_state_not_rewritten_by_repair=True))
note='E710isolatedpinnedfunctions20fixtures/5152syntheticquestions audited:metricsagree, distinctgatepaths234wholeverdictdifferences; fallback/parser/cachebehavior explicit. No native/fullCLI/paperreplication. Inventory-conditioned boundary question next.'
print(seal('E710','reports/E710_ISOLATED_BENCHMARK_BEHAVIOR_REPORT.md',note,[new.as_posix(),'logs/project_state_archives/PROJECT_STATE_pre_E710_registration.md','src/statistics/pinned_boundary_functions.py','tests/test_pinned_boundary_functions.py'],'Isolated source-function qualification on synthetic inputs, no native benchmark reproduction or historical decoding',b))
