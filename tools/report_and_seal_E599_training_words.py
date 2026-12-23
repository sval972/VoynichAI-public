from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E599_preregistration.json','data/metadata/E599_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for tag in ['E599_SHARED_TRAIN_WORD_CASEPACK','E599_INDEPENDENT_SHARED_SELECTION_ROUTE_AUDIT']:check_guard(tag)
a=load('results/E599/v1/independent_shared_selection_route_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']) and len(a['selected_words'])==6 and all(r['complete'] for r in a['source_routes'])
dump(Path('results/E599/retention_validation.json'),dict(status='pass_independent_shared_TRAIN_casepack',selected_words=a['selected_words'],cohort_loci=679,eligible_types=187,source_records=12,all_routes_complete=True,no_cipher_inference=True))
print(seal('E599','reports/E599_INDEPENDENT_TRAIN_WORD_CASEPACK_REPORT.md','E599 independent six-type TRAIN extension selected from679shared prose loci; all12source route lists complete (2/4alternatives). Native option tests next; no reading claim.',['src/statistics/shared_training_word_selection.py','tests/test_shared_training_word_selection.py'],'Independent TRAIN word choice and full source route casepack; no cipher result',bindings))
