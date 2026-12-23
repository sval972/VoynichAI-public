"""Record the direct human approval received in this research thread."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]

def main():
    output=ROOT/'data/metadata/q_prefix_transport_human_approval.json'
    assert not output.exists()
    prep=json.loads((ROOT/'data/metadata/q_prefix_transport_preparation.json').read_text())
    freeze_path=ROOT/'data/metadata/q_prefix_transport_code_freeze.json'
    assert not (ROOT/'results/E1111').exists()
    record=dict(utc=datetime.now(timezone.utc).isoformat(),status='APPROVED_BY_HUMAN',
        protocol_sha256=prep['bindings']['experiments/PROPOSED_Q_PREFIX_VAL_TRANSPORT.md'],
        code_freeze_sha256=hashlib.sha256(freeze_path.read_bytes()).hexdigest(),
        groups=prep['groups'],pages=prep['pages'],
        human_instruction='Authorize this exact VAL transport scope',
        exact_question='Authorize the frozen q-prefix transport test on 17 previously evaluated E128 VAL groups (34 pages), excluding f57, with FINAL/provider TEST kept closed? The complete protocol and tested code are in experiments/PROPOSED_Q_PREFIX_VAL_TRANSPORT.md. Your protected-data rule requires separate authorization for this step; these groups will not be described as pristine confirmation.',
        origin='Direct human reply to request_user_input_async in this thread, 26 October 2026',
        scope_not_pristine_confirmation=True,no_final_or_provider_test=True,no_f57_body_features=True)
    output.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    print('Exact human approval recorded against frozen code/protocol; no source opened')

if __name__=='__main__':
    main()
