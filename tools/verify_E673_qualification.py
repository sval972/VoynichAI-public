from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E673_candidates import candidates
from tools.E673_independent_format import independent_index
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E673_'+n+'.json')['bindings'])
check_guard('E673_AUTHENTIC_FORMAT_QUALIFICATION');out=Path('results/E673/v1/QUALIFICATION');s=load(out/'summary.json');assert s['status']=='COMPLETE' and s['cases']==4096 and s['fixtures']==16;n=0
for c,row in zip(candidates(),read(out/'cases.jsonl.gz'),strict=True):assert c==row['case'];assert row['index']==independent_index(c['raw_utf8_text'].encode('utf8'),c['source_role']);n+=1
assert n==4096;dump(out/'independent_audit.json',dict(all_complete=True,cases=n,fixtures=16,no_format_producer_import=True));print(dict(cases=n))
