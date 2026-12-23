from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E595_preregistration.json','data/metadata/E595_input_freeze.json','data/metadata/E595_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for t in ['E595_NATIVE_QUESTION_PREPARATION','E595_NATIVE_CUSTOM_DECISIONS','E595_INDEPENDENT_NATIVE_LITERAL_AUDIT']:check_guard(t)
a=load('results/E595/v1/independent_native_literal_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']) and a['questions']==118 and a['native_L2_projected_counts']=={'POSSIBLE':256}
dump(Path('results/E595/retention_validation.json'),dict(status='pass_independent_native_positive_feasibility',questions=118,counts=a['counts'],native_L2_cells=256,native_L2_possible=256,all_six_prior_word_choices_possible=True,no_translation_or_language_identification=True))
print(seal('E595','reports/E595_INDEPENDENT_NATIVE_FEASIBILITY_REPORT.md','E595 all 256 native two-symbol cells have literal fits; six old word choices agree, all four vocabulary sets possible. Small sample does not discriminate languages; independent training constraints next.',[],'Exact positive feasibility on existing six TRAIN word types; no language or semantic result',bindings))
