from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E609_preregistration.json','data/metadata/E609_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for tag in ['E609_SHARED_TRAIN_WORD_CASEPACK','E609_INDEPENDENT_SHARED_SELECTION_ROUTE_AUDIT']:check_guard(tag)
a=load('results/E609/v1/independent_extension_prefix_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']) and a['all_routes_complete'];dump(Path('results/E609/retention_validation.json'),dict(status='pass_extended_TRAIN_ranking_and_complete_routes',selected_words=a['cumulative_additional_types'],new_six=a['new_six'],source_records=24,all_routes_complete=True,no_native_cipher_result=True));print(seal('E609','reports/E609_NEXT_SHARED_TRAIN_TYPES_REPORT.md','E609next six types chey/qokedy/qokaiin/shey/aiin/chol follow unchanged TRAIN ranking;24source route lists complete, old prefix identical. Eighteen-type test not yet run.',['src/statistics/shared_training_word_selection.py','tests/test_shared_training_word_selection.py']+[s.as_posix() for s in Path('cache/E609_generated').iterdir() if s.is_file()],'Adaptive TRAIN data packaging only; no new cipher/holdout/translation result',bindings))
