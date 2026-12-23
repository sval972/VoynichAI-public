from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E603_preregistration.json','data/metadata/E603_input_freeze.json','data/metadata/E603_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for tag in ['E603_DICTIONARY_GRAPH_PREPARATION','E603_DICTIONARY_GRAPH_MEMBERSHIP_MATRIX','E603_INDEPENDENT_DICTIONARY_GRAPH_AUDIT']:check_guard(tag)
a=load('results/E603/v1/independent_dictionary_graph_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']) and a['all_complete'];dump(Path('results/E603/retention_validation.json'),dict(status='pass_exact_dictionary_graph_language_and_known_key_matching',small_questions=3901440,scale_questions=5000,fixtures=12,no_native_or_unknown_key_inference=True));print(seal('E603','reports/E603_DICTIONARY_GRAPH_QUALIFICATION_REPORT.md','E603 exact dictionary graphs match all3,901,440small/5,000scale known-key questions and complete word languages;12fixtures,0censor. Symbolic independent formulation next.',['src/statistics/finite_dictionary_dag.py','tests/test_finite_dictionary_dag.py','research/notes/E603_FINITE_DICTIONARY_GRAPH_PROOF.md'],'Constructed exact word-language/matching qualification, no unknown-key or native result',bindings))
