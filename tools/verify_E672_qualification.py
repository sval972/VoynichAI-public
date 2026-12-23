from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E672_candidates import candidates
from tools.E672_independent_lines import verify_lines
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E672_'+n+'.json')['bindings'])
check_guard('E672_HEADING_QUALIFICATION');out=Path('results/E672/v1/QUALIFICATION');s=load(out/'summary.json');assert s['status']=='COMPLETE' and s['cases']==2048 and s['fixtures']==12
n=0
for c,row in zip(candidates(),read(out/'cases.jsonl.gz'),strict=True):assert c==row['case'];verify_lines(c['raw_utf8_text'].encode('utf8'),c['body_start_byte'],row['lines']);n+=1
assert n==2048;dump(out/'independent_audit.json',dict(all_complete=True,cases=n,fixtures=12,no_line_producer_import=True));print(dict(cases=n))
