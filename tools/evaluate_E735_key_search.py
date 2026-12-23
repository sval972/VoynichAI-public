from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E735_unknown_output_freeze.json')['bindings'])
check_guard('E735_UNKNOWN_VISIBLE_KEY');assert load('results/E735/v1/known_gate.json')['status']=='PASS'
t=load('results/E735/v1/reference_truth.json');s=load('results/E735/v1/unknown/summary.json');keys=readgz('results/E735/v1/unknown/accepted_keys.jsonl.gz')
present=any(k['mapping']==t['reference_visible_key'] for k in keys)
if s['status']=='EXACT' and not present:status='CORRECTNESS_FAILURE_REFERENCE_KEY_MISSING'
elif s['status']=='CENSORED':status='SEARCH_INSUFFICIENT'
else:status='EXACT_KEY_ENUMERATION'
p=Path('results/E735/v1/evaluation.json');assert not p.exists()
dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),status=status,P0='PENDING_INDEPENDENT_AUDIT',P1='PASS' if keys else 'NOT_ACHIEVED_WITHIN_CAP',P2='PASS' if present else 'NOT_ACHIEVED_WITHIN_CAP',reference_visible_key_found=present,exact_key_count=s['exact_key_count'],accepted_key_lower_bound=len(keys),unobserved_plaintext_units=52-21,uniqueness_claim=False,unknown_outputs_frozen_before_this_comparison=True,unknown_output_freeze_sha256=sha('data/metadata/E735_unknown_output_freeze.json'),evaluate_code_sha256=sha(__file__),native_key_or_language_claim=False))
print(dict(status=status,P1=bool(keys),P2=present))
