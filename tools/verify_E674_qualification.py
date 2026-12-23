from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E674_candidates import candidates
from tools.E673_independent_format import independent_index
from tools.E674_independent_events import expected_alignment
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E674_'+n+'.json')['bindings'])
check_guard('E674_EVENT_ALIGNMENT_QUALIFICATION');out=Path('results/E674/v1/QUALIFICATION');s=load(out/'summary.json');assert s['status']=='COMPLETE' and s['cases']==1024 and s['fixtures']==16;n=0;counts=collections.Counter()
for c,row in zip(candidates(),read(out/'cases.jsonl.gz'),strict=True):
    assert row['case']==c;a=independent_index(c['cipher_text'].encode('utf8'),'CIPHER_INPUT_DEVELOPMENT');b=independent_index(c['answer_text'].encode('utf8'),'TRUTH_ONLY_DEVELOPMENT');expected=expected_alignment(a,b);assert row['alignment']==expected;counts[str(expected['candidate_pairing_ready'])]+=1;n+=1
assert n==1024 and counts['True']>0 and counts['False']>0;dump(out/'independent_audit.json',dict(all_complete=True,fixtures=16,cases=n,readiness_counts=dict(counts),no_format_or_alignment_producer_import=True));print(dict(cases=n,readiness=dict(counts)))
