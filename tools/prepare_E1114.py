"""Register two-sided TRAIN remainder question before new analysis code."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    out=ROOT/'data/metadata/E1114_preregistration.json';assert not out.exists()
    old=json.loads((ROOT/'data/metadata/E1107_preregistration.json').read_text())['bindings']
    paths=['results/E030/v1/records.jsonl.gz','results/E030/v1/memberships.json','data/metadata/folio_split.json',
        'results/E712/v1/ZL_strict-v1_native_STA/analysis.json','results/E712/v1/IT_strict-v1_native_STA/analysis.json']
    bindings={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths}
    assert all(old[p]==bindings[p] for p in paths)
    for p in ('experiments/E1114_TWO_SIDED_REMAINDER_PROTOCOL.md','tools/prepare_E1114.py',
        'src/statistics/q_prefix_conditioning.py','src/statistics/conditional_layout.py',
        'src/statistics/hypergeometric_recurrence_reference.py','tools/audit_E1109.py'):
        bindings[p]=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    out.write_text(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),before_new_analysis=True,
        TRAIN_only=True,phase_seconds=600,output_cap_bytes=33554432,bindings=bindings),indent=2)+'\n',encoding='utf-8')
    print('E1114 registered; exact two-sided spelling contexts and original inputs frozen')
if __name__=='__main__':main()
