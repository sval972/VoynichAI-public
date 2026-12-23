"""Register complete-line conditional ordering before analysis implementation."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
def main():
    out=ROOT/'data/metadata/E1115_preregistration.json';assert not out.exists()
    old=json.loads((ROOT/'data/metadata/E1107_preregistration.json').read_text())['bindings']
    base=['results/E030/v1/records.jsonl.gz','results/E030/v1/memberships.json','data/metadata/folio_split.json']
    paths=base+['experiments/E1115_COMPLETE_LINE_ORDER_PROTOCOL.md','tools/prepare_E1115.py',
        'src/statistics/line_reset.py','results/E1108/v1/ZL_EVA/boundary_eligibility.json.gz',
        'results/E1108/v1/IT_EVA/boundary_eligibility.json.gz',
        'logs/line_order_preparation/check_geometry.py','logs/line_order_preparation/geometry.txt']
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths}
    assert all(old[p]==hashes[p] for p in base)
    out.write_text(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),before_analysis_code=True,
        TRAIN_only=True,phase_seconds=600,output_cap_bytes=33554432,bindings=hashes),indent=2)+'\n',encoding='utf-8')
    print('E1115 registered; whole-line inventory/length/word-affinity laws frozen')
if __name__=='__main__':main()
