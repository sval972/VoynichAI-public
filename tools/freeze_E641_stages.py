from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E641_preregistration.json');verify_bindings(p['bindings']);stage=sys.argv[1]
if stage=='qualification_code':
    paths=['src/statistics/sparse_expansion_refutation_tables.py','src/statistics/sparse_refutation_verifier.py','tests/test_sparse_refutation_verifier.py','data/metadata/E641_adapter_derivation_receipt.json','data/metadata/E641_budget_clarification.json']+[q.as_posix() for q in Path('tools').glob('*E641*.py')];meta=dict(fixtures=54,test_modules=['tests.test_sparse_refutation_verifier','tests.test_sparse_expansion_tables','tests.test_finite_support_table_decision','tests.test_finite_support_table_bitset_decision','tests.test_finite_support_refutations','tests.test_E640_deep_refutations'])
elif stage=='qualification_output':
    verify_bindings(load('data/metadata/E641_qualification_code_freeze.json')['bindings']);check_guard('E641_SOURCEFREE_SPARSE_PROOF_QUALIFICATION');paths=[q.as_posix() for q in Path('results/E641/v1/QUAL').rglob('*') if q.is_file()];meta=dict(before_independent_audit=True)
else:raise ValueError('Unregistered freeze stage')
target=Path('data/metadata/E641_'+stage+'_freeze.json');assert not target.exists();dump(target,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},stage=stage,**meta))
