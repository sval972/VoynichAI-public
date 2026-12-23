"""Freeze a single common-eligibility full-line diagnostic before new code."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def main():
    paths=['experiments/E1125_ELIGIBLE_LINE_PROTOCOL.md','experiments/20261031_CYCLE5_NEXT_DECISION.md','tools/prepare_E1125.py',
        'results/E1124/manifest.json','results/E1122/manifest.json','data/metadata/E1124_code_freeze.json',
        'src/statistics/productive_q_words.py','tools/E1112_word_oracle.py']
    value=dict(utc=datetime.now(timezone.utc).isoformat(),before_new_analysis_code=True,derived_TRAIN_only=True,phase_seconds=900,output_cap_bytes=33554432,
        primary='full-line probability conditional only on original >=3word eligibility',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
    with (R/'data/metadata/E1125_preregistration.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
    print('E1125 registered: common eligibility normalization, frozen models only')
if __name__=='__main__':main()
