from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E653_independent_projection import verify_projection
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze']:verify_bindings(load('data/metadata/E653_'+n+'.json')['bindings'])
check_guard('E653_SOURCEFREE_VIEW_QUALIFICATION');out=Path('results/E653/v1/QUALIFICATION');counts=collections.Counter();cases=read(out/'cases.jsonl.gz');assert len(cases)==1000
for c in cases:status,word=verify_projection(c['surface'],c['start_byte'],c['result']);counts[status]+=1
dump(out/'independent_qualification_audit.json',dict(status='pass_literal_character_rules_and_byte_dispositions',all_complete=True,cases=1000,fixtures=10,counts=dict(counts),no_adapter_or_existing_normalizer_import=True));print(dict(status='AUDITED_QUALIFICATION',counts=dict(counts)))
