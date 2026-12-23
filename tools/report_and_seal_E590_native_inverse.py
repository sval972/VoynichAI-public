from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E590_preregistration.json','data/metadata/E590_input_freeze.json','data/metadata/E590_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for tag in ['E590_NATIVE_INVERSE_INPUT_PREPARATION','E590_NATIVE_INVERSE_FEASIBILITY','E590_INDEPENDENT_LITERAL_SOURCE_AUDIT']:check_guard(tag)
a=load('results/E590/v1/independent_literal_source_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']);dump(Path('results/E590/retention_validation.json'),dict(status='pass_with_preserved_phase_censoring',completed=341,registered=528,counts=a['counts'],native_possible=6,known_possible=5,not_run=187,no_language_or_translation_claim=True))
print(seal('E590','reports/E590_NATIVE_INVERSE_LITERAL_FEASIBILITY_REPORT.md','E590 validates six conditional native dictionary fits (three English/one Hebrew/two Latin) under the inverse two-atom family; all are nonunique partial rules, no language/translation. Preserves 159 UNKNOWN and 187 unrun models; exact alphabet-capacity bridge and independent checking next.',['src/statistics/native_inverse_casepack.py','tests/test_native_inverse_casepack.py','logs/project_state_archives/PROJECT_STATE_pre_E590_strategy_refresh.md'],'Existing exposed TRAIN routes, complete formal alphabets, fixed finite lexica; no decipherment',bindings))
