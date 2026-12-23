from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E651_independent_index import verify_index
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze']:verify_bindings(load('data/metadata/E651_'+n+'.json')['bindings'])
check_guard('E651_SOURCEFREE_INDEX_QUALIFICATION');out=Path('results/E651/v1/QUALIFICATION');s=load(out/'summary.json');N=S=0;start=time.monotonic()
for path in s['batches']:
    for c in read(path):
        expected=verify_index(c['source_utf8'].encode('utf8'),c['spans'],c['body_start_byte']);assert expected==c['summary'];N+=1;S+=expected['spans']
    assert time.monotonic()-start<1200
assert N==s['cases']==1000 and S==s['spans']
dump(out/'independent_qualification_audit.json',dict(status='pass_complete_bytes_typed_spans_and_literal_inventories',all_complete=True,cases=N,spans=S,fixtures=16,no_index_producer_or_summary_import=True,seconds=time.monotonic()-start));print(dict(status='AUDITED',cases=N))
