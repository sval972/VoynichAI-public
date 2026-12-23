"""Freeze the empirical-word mask ablation before new analysis code."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def main():
    paths=['experiments/E1121_EMPIRICAL_MASK_ABLATION_PROTOCOL.md','tools/prepare_E1121.py','results/E1120/manifest.json',
        'data/metadata/E1120_v2_code_freeze.json','data/metadata/E1120_v1_pre_native_park.json',
        'src/statistics/productive_q_words.py','src/statistics/boundary_masks_v2.py',
        'tools/E1112_word_oracle.py','tools/audit_E1112.py','tools/E1120_mask_oracle_v2.py']
    value=dict(utc=datetime.now(timezone.utc).isoformat(),before_new_analysis_code=True,derived_TRAIN_only=True,
        phase_seconds=900,output_cap_bytes=134217728,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
    with (R/'data/metadata/E1121_preregistration.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
    print('E1121 empirical mask ablation registered; no new raw source or mask outcomes')
if __name__=='__main__':main()
