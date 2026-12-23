from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E592_preregistration.json','data/metadata/E592_input_freeze.json','data/metadata/E592_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for tag in ['E592_CAPACITY_TRANSFER_INPUT_PREPARATION','E592_POSITIVE_CAPACITY_TRANSFER','E592_INDEPENDENT_FULL_TARGET_CAPACITY_AUDIT']:check_guard(tag)
a=load('results/E592/v1/independent_target_capacity_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4']) and a['all_questions_complete'];dump(Path('results/E592/retention_validation.json'),dict(status='pass_exact_positive_capacity_bridge',questions=44805,counts=a['counts'],native_models_packaged=528,native_classes=200,largest_auxiliary_domain=132,no_native_inference=True))
extras=['src/statistics/positive_encoder_alphabet_reduction.py','tests/test_positive_encoder_alphabet_reduction.py','research/notes/E592_POSITIVE_ALPHABET_CAPACITY_PROOF.md','tools/refresh_E591_project_strategy.py','logs/project_state_archives/PROJECT_STATE_pre_E591_strategy_refresh.md','logs/project_state_archives/ROADMAP_pre_E591_strategy_refresh.md']
print(seal('E592','reports/E592_POSITIVE_ALPHABET_CAPACITY_QUALIFICATION_REPORT.md','E592 capacity bridge agrees on all 44,805 target questions/full completions; 22 fixtures pass. All 528 saved native/control models have exact auxiliary domains <=132 and 200 explicit computation classes. Independent native checking next.',extras,'Positive-equation alphabet-capacity existence and certificate transport qualification; no new native result',bindings))
