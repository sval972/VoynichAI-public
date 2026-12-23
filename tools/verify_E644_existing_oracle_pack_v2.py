"""Verify the preserved pack; do not claim its original creation was guarded."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read
for n in ['preregistration','input_freeze','blind_code_freeze','blind_output_freeze','oracle_receipt_amendment_v2']:verify_bindings(load('data/metadata/E644_'+n+'.json')['bindings'])
check_guard('E644_INDEPENDENT_BLIND_CALIBRATION_AUDIT');old={c['case_id']:c for c in read('results/E644/v1/INPUT/models_without_answers.jsonl.gz')};truth={t['case_id']:t for t in load('results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json')};rows=read('results/E644/v1/ORACLE_INPUT/models_with_lengths_only.jsonl.gz');assert len(rows)==32 and len({c['case_id'] for c in rows})==32
for c in rows:
    assert set(c)=={'case_id','spec','unit_lengths'} and c['spec']==old[c['case_id']]['spec'];key=dict(truth[c['case_id']]['actual_key']);assert c['unit_lengths']==[len(key[u]) for u in c['spec']['unit_inventory']]
dump(Path('results/E644/v1/ORACLE_INPUT/independent_existing_pack_verification_v2.json'),dict(status='pass_existing_exact_pack_without_regeneration',all_complete=True,models=32,original_creation_outside_guard_disclosed=True,guarded_operation_is_verification_only=True,no_search_or_key_values_in_worker_pack=True));print(dict(status='VERIFIED_EXISTING_ORACLE_PACK',models=32))
