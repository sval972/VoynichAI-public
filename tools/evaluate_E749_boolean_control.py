from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E749_unknown_output_freeze.json')['bindings']);check_guard('E749_FRESH_BOOLEAN_UNKNOWN')
s=load('results/E749/v1/unknown/summary.json');truth=load('results/E749/v1/reference_truth.json');keys=readgz('results/E749/v1/unknown/accepted_key.jsonl.gz') if s['solver_calls'] else []
if keys:
    assert len(keys)==1;match=keys[0]['mapping']==truth['reference_visible_key'];status='REFERENCE_KEY_CANDIDATE' if match else 'DISTINCT_VALID_KEY_CANDIDATE';P1='CANDIDATE_PENDING_AUDIT';P2='PASS' if match else 'FAIL';nonunique=not match
else:
    status=s['status'];P1='NOT_ACHIEVED';P2='NOT_ACHIEVED';match=False;nonunique=False
out=Path('results/E749/v1/evaluation.json');assert not out.exists();dump(out,dict(utc=datetime.now(timezone.utc).isoformat(),status=status,P0='PENDING_INDEPENDENT_AUDIT',P1=P1,P2=P2,reference_key_found=match,nonuniqueness_pending_independent_certificate=nonunique,distinct_keys_lower_bound=2 if nonunique else 1,exact_key_count=None,unknown_output_freeze_sha256=sha('data/metadata/E749_unknown_output_freeze.json'),no_native_language_sound_or_meaning_claim=True));print(dict(status=status,P2=P2))
