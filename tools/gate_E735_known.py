from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E735_known_output_freeze.json')['bindings'])
check_guard('E735_KNOWN_MAP_CONTROL')
s=load('results/E735/v1/known/summary.json');truth=load('results/E735/v1/reference_truth.json')
keys=readgz('results/E735/v1/known/accepted_keys.jsonl.gz')
assert s['status']=='EXACT' and s['exact_key_count']==1 and s['exact_analysis_count']==truth['E734_expected_known_map_analysis_count']
assert len(keys)==1 and keys[0]['mapping']==truth['reference_visible_key'] and keys[0]['witness']['output']==truth['plaintext_unit_stream']
p=Path('results/E735/v1/known_gate.json');assert not p.exists()
dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',expected_analysis_count=truth['E734_expected_known_map_analysis_count'],known_output_freeze_sha256=sha('data/metadata/E735_known_output_freeze.json'),gate_code_sha256=sha(__file__),unknown_search_authorized_by_preregistered_gate=True))
print('KNOWN_MAP_GATE_PASS')
