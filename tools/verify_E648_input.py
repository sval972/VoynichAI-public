from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E648_input_freeze.json')['bindings']);check_guard('E648_ANSWERFREE_CONTROL_PREPARATION')
expected={}
for path in load('results/E644/v1/BLIND/summary.json')['case_paths']:
    d,=read(path);assert d['compilation']['status']=='COMPLETE';expected[d['case_id']]=[[r['bindings'] for r in g['rows']] for g in d['compilation']['tables']]
specs={c['case_id']:c['spec'] for c in read('results/E644/v1/INPUT/models_without_answers.jsonl.gz')};pack=read('results/E648/v1/INPUT/models_and_complete_factors_without_answers.jsonl.gz');assert len(pack)==32 and [c['case_id'] for c in pack]==sorted(expected)
for c in pack:
    assert set(c)=={'case_id','spec','groups'} and c['spec']==specs[c['case_id']] and c['groups']==expected[c['case_id']] and len(c['groups'])==42
dump(Path('results/E648/v1/INPUT/independent_input_audit.json'),dict(status='pass_exact_answerfree_pack_identity',all_complete=True,cases=32,no_teacher_lengths_keys_or_answers=True,no_new_full_table_coverage_claim=True));print(dict(status='AUDITED_INPUT',cases=32))
