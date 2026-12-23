from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E596_preregistration.json','data/metadata/E596_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for t in ['E596_TRAIN_CAPACITY_MATRIX_V2','E596_INDEPENDENT_TRAIN_CAPACITY_AUDIT']:check_guard(t)
failed=load('logs/storage_resume_2026_10_03/E596_TRAIN_CAPACITY_MATRIX_guard.json');assert failed['worker_returncode']==1 and not failed['storage_events'] and not failed['stop_reason'];a=load('results/E596/v1/independent_capacity_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']) and a['excluded']==5
dump(Path('results/E596/retention_validation.json'),dict(status='pass_fixed_functional_training_capacity',cells=8,excluded=5,witness_types=a['witness_types'],vocabulary_types=a['vocabulary_types'],no_language_exclusion=True))
print(seal('E596','reports/E596_TRAIN_VOCABULARY_CAPACITY_REPORT.md','E596 five of eight fixed-dictionary whole-TRAIN functional models fail vocabulary capacity: ZL 1,923/IT 3,744 distinct eligible types. Languages remain unexcluded; small fits are partial tests.', ['src/statistics/functional_vocabulary_capacity.py','tests/test_functional_vocabulary_capacity.py'],'Training-only exact finite vocabulary capacity, witnesses separate; no language rejection',bindings))
