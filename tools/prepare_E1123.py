"""Register one matched-marginal cut-law comparison before new analysis code."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def main():
    paths=['experiments/20261030_CYCLE5_CANDIDATE_DECISION.md','experiments/E1123_MATCHED_MARGINAL_PROJECTION_PROTOCOL.md','tools/prepare_E1123.py',
        'results/E1122/manifest.json','results/E1121/manifest.json','data/metadata/E1122_code_freeze.json','tools/E1122_gap_oracle.py']
    value=dict(utc=datetime.now(timezone.utc).isoformat(),before_new_analysis_code=True,derived_TRAIN_only=True,new_fit=False,
        phase_seconds=900,output_cap_bytes=134217728,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
    with (R/'data/metadata/E1123_preregistration.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
    print('E1123 registered; matched-marginal product, total/placement/count, no new native score yet')
if __name__=='__main__':main()
