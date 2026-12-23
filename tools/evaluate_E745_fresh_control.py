from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E745_unknown_output_freeze.json')['bindings'])
for a in ('base','filtered'):check_guard('E745_'+a.upper()+'_UNKNOWN')
truth=load('results/E745/v1/reference_truth.json');key=truth['reference_visible_key'];p=load('results/E745/v1/pruning/summary.json')
arms={}
for arm in ('base','filtered'):
    s=load('results/E745/v1/'+arm+'/summary.json');keys=readgz('results/E745/v1/'+arm+'/accepted_keys.jsonl.gz');found=any(k['mapping']==key for k in keys)
    assert not (s['status']=='EXACT' and not found),'CORRECTNESS_FAILURE_COMPLETE_SEARCH_LOST_REFERENCE'
    arms[arm]=dict(summary=s,root=load('results/E745/v1/'+arm+'/root_summary.json'),reference_found=found)
f=arms['filtered'];P3='PASS' if f['summary']['valid_key_count_lower_bound'] else 'NOT_ACHIEVED_WITHIN_CAP';P4='PASS' if f['reference_found'] else 'NOT_ACHIEVED_WITHIN_CAP'
status='REFERENCE_KEY_FOUND_WITHOUT_UNIQUENESS_CLAIM' if f['reference_found'] else 'SEARCH_INSUFFICIENT'
out=Path('results/E745/v1/evaluation.json');assert not out.exists()
dump(out,dict(utc=datetime.now(timezone.utc).isoformat(),status=status,P0='PENDING_INDEPENDENT_AUDIT',P1='PASS',P2='PASS' if p['domain_pairs']<p['initial_domain_pairs'] else 'FAIL',P3=P3,P4=P4,pruning=p,arms=arms,unknown_output_freeze_sha256=sha('data/metadata/E745_unknown_output_freeze.json'),pruning_extra_compute=True,equal_total_compute_benchmark=False,no_native_language_key_or_meaning_claim=True));print(dict(status=status,P2=p['domain_pairs']<p['initial_domain_pairs'],P3=P3,P4=P4))
