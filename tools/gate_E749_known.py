from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E749_known_output_freeze.json')['bindings']);check_guard('E749_KNOWN_MAP_CONTROL');truth=load('results/E749/v1/reference_truth.json');s=load('results/E749/v1/known/summary.json');k=readgz('results/E749/v1/known/accepted_keys.jsonl.gz')
assert s['status']=='EXACT' and s['exact_key_count']==1 and s['exact_analysis_count']==truth['E734_expected_count'] and len(k)==1 and k[0]['mapping']==truth['reference_visible_key'] and k[0]['witness']['output']==truth['plaintext_unit_stream']
p=Path('results/E749/v1/known_gate.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',expected_analysis_count=truth['E734_expected_count'],known_output_freeze_sha256=sha('data/metadata/E749_known_output_freeze.json')));print(dict(status='KNOWN_GATE_PASS',labelled_analyses=truth['E734_expected_count']))
