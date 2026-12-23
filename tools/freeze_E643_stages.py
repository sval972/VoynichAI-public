from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E643_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/statistics/fixed_length_support.py','tests/test_fixed_length_support.py']+[q.as_posix() for q in Path('tools').glob('*E643*.py')];extra=dict(fixtures=58,test_modules=['tests.test_fixed_length_support','tests.test_query_key_enumeration','tests.test_word_pattern_support','tests.test_finite_support_table_decision','tests.test_finite_support_table_bitset_decision'],max_words=100000,max_rows_per_group=100000,max_total_rows=1000000,max_pairs=2000000)
elif stage=='output':
    verify_bindings(load('data/metadata/E643_code_freeze.json')['bindings']);check_guard('E643_SOURCEFREE_EXACT_LENGTH_QUALIFICATION');paths=[q.as_posix() for q in Path('results/E643/v1').rglob('*') if q.is_file()];extra=dict(before_independent_audit=True,before_scale_truth_audit_parsing=True)
else:raise ValueError('Unsupported stage')
p=Path('data/metadata/E643_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},stage=stage,**extra))
