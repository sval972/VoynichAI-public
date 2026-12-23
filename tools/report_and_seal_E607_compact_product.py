from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E607_preregistration.json','data/metadata/E607_input_freeze.json','data/metadata/E607_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for tag in ['E607_COMPACT_INPUT_PREPARATION','E607_COMPACT_DUAL_MATRIX','E607_INDEPENDENT_COMPACT_DUAL_AUDIT']:check_guard(tag)
a=load('results/E607/v1/independent_dual_compact_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']) and a['all_complete'];dump(Path('results/E607/retention_validation.json'),dict(status='pass_compact_ordinary_and_formalUD_full_key_qualifications',all_complete=True,questions=559770,fixtures=30,base_counts=a['base_counts'],UD_counts=a['UD_counts'],no_native_inference=True));print(seal('E607','reports/E607_COMPACT_PRODUCT_DUAL_QUALIFICATION_REPORT.md','E607compact Boolean/equality formulation agrees on all559,770ordinary/formalUD questions and completion families;30fixtures,0unknown. Original-input native check next.',['src/statistics/compact_dictionary_dag_decision.py','tests/test_compact_dictionary_dag_decision.py','research/notes/E607_COMPACT_PRODUCT_EXACTNESS.md'],'Source-free compact exact formulation qualification only; timing descriptive, no native inference',bindings))
