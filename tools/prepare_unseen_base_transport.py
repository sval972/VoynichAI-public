"""Bind proposed derived-VAL scope without decompressing any protected ledger."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    out=ROOT/'data/metadata/unseen_base_transport_preparation.json';assert not out.exists()
    scope=json.loads((ROOT/'data/metadata/E1111_exposure_log.json').read_text())
    assert scope['status']=='CLOSED_BUDGET_CONSUMED' and scope['remaining_body_passes']==0
    old=json.loads((ROOT/'results/E1111/manifest.json').read_text())['bindings']
    paths=[f'results/E1111/v1/{c}/occurrences.jsonl.gz' for c in ('ZL_EVA','ZL_STA','IT_EVA','IT_STA')]
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths};assert all(old[p]==h for p,h in hashes.items())
    for p in ('experiments/PROPOSED_UNSEEN_BASE_VAL_TRANSPORT.md','tools/prepare_unseen_base_transport.py',
        'results/E030/v1/records.jsonl.gz','results/E030/v1/memberships.json','data/metadata/folio_split.json',
        'results/E712/v1/ZL_strict-v1_native_STA/analysis.json','results/E712/v1/IT_strict-v1_native_STA/analysis.json',
        'data/metadata/E1111_exposure_log.json','results/E1111/manifest.json','results/E1116/manifest.json'):
        hashes[p]=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    for p in sorted((ROOT/'logs/unseen_base_transport_preparation').glob('*')):
        if p.is_file():hashes[p.relative_to(ROOT).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    out.write_text(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),status='NOT_AUTHORIZED',
        protocol_sha256=hashes['experiments/PROPOSED_UNSEEN_BASE_VAL_TRANSPORT.md'],groups=scope['groups'],pages=scope['pages'],
        protected_body_opened=False,old_E1111_source_budget_unchanged_zero=True,phase_seconds=600,output_cap_bytes=33554432,
        bindings=hashes),indent=2)+'\n',encoding='utf-8')
    print('Proposed unseen-base scope bound; protected bytes opaque-hashed only, no decomposition')
if __name__=='__main__':main()
