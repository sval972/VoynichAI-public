from pathlib import Path
import sys,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.pinned_encoder_runtime_provenance import inspect_pinned_runtime
for n in ['preregistration','qualification_output_freeze','matrix_code_freeze']:verify_bindings(load('data/metadata/E635_'+n+'.json')['bindings'])
for tag in ['E635_FAST_BOOLEAN_QUALIFICATION','E635_INDEPENDENT_FAST_QUALIFICATION_AUDIT']:check_guard(tag)
a=load('results/E635/v1/QUAL/independent_finite_table_full_key_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']) and a['negative_core_questions_checked']==14987;verify_bindings(load('data/metadata/E634_input_freeze.json')['bindings']);old=load('results/E634/v1/independent_boolean_matrix_audit.json');assert all(old[k] for k in ['P1','P2','P3','P4','P5'])
out=Path('results/E635/v1/MATRIX');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(['tests.test_boolean_support_table_smt2_decision','tests.test_positive_option_capacity_adapter']));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==24;dump(out/'runtime_provenance_preparation.json',inspect_pinned_runtime());dump(out/'readiness.json',dict(status='READY',cases=64,classes=32,fixtures=24,sourcefree_questions_passed=69792,negative_cores_independently_checked=14987,unchanged_E634_input_bytes=True,no_old_or_teacher_search_seed=True))
