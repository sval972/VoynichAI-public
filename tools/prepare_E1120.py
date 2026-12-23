"""Register finite conditional boundary-mask study before new implementation."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def main():
    paths=['experiments/E1120_BOUNDARY_MASK_PROTOCOL.md','tools/prepare_E1120.py',
        'results/E030/v1/records.jsonl.gz','results/E030/v1/memberships.json','data/metadata/folio_split.json',
        'data/metadata/E005_development_folds.json','src/statistics/productive_q_words.py',
        'tools/E1112_word_oracle.py','tools/audit_E1112.py']
    value=dict(utc=datetime.now(timezone.utc).isoformat(),before_new_analysis_code=True,TRAIN_only=True,
        views=['ZL|strict-v1','IT|strict-v1'],phase_seconds=900,output_cap_bytes=268435456,
        bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
    with (R/'data/metadata/E1120_preregistration.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
    print('E1120 registered: common unspaced stream/k, full conditional mask probabilities, no native fits yet')
if __name__=='__main__':main()
