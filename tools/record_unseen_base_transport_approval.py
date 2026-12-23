"""Run ONLY after the human supplies the exact new derived-VAL approval."""
import argparse,hashlib,json
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('human_instruction');a=parser.parse_args()
    assert a.human_instruction=='Authorize this exact derived-VAL scope','Exact direct human approval required'
    out=ROOT/'data/metadata/unseen_base_transport_human_approval.json';assert not out.exists()
    assert not (ROOT/'results/E1117').exists()
    prep=load('data/metadata/unseen_base_transport_preparation.json')
    manifest='results/unseen_base_transport_preparation/manifest.json'
    for p,h in load(manifest)['bindings'].items():assert sha(p)==h,p
    receipt=dict(utc=datetime.now(timezone.utc).isoformat(),status='APPROVED_BY_HUMAN',
        protocol_sha256=prep['protocol_sha256'],code_freeze_sha256=sha('data/metadata/unseen_base_transport_code_freeze.json'),
        train_fit_freeze_sha256=sha('data/metadata/unseen_base_transport_TRAIN_freeze.json'),
        preparation_manifest_sha256=sha(manifest),groups=prep['groups'],pages=prep['pages'],human_instruction=a.human_instruction,
        exact_question='Authorize the frozen unseen-base q/y test using only E1111 derived records for the same17previously used VALgroups/34pages (f57excluded), one producer+auditor pass each? No raw transcription/image/FINAL/providerTEST access. The complete tested protocol is experiments/PROPOSED_UNSEEN_BASE_VAL_TRANSPORT.md. Your closed-data rule and E1111consumed authorization require this separate scope; it is not pristine confirmation.',
        origin='Direct human reply to the new derived-VAL scope question in this thread; do not substitute E1111approval',
        original_E1111_source_body_budget_unchanged_zero=True,not_pristine_confirmation=True)
    out.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print('Exact new derived-VAL approval recorded; no protected record read')
if __name__=='__main__':main()
