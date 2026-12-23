"""Prospectively register one free-line cross-line recurrence ensemble."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def main():
    paths=['experiments/E1126_FREE_LINE_COLLISION_PROTOCOL.md','tools/prepare_E1126.py','results/E1124/manifest.json','results/E1125/manifest.json',
        'results/E1122/manifest.json','data/metadata/E1124_code_freeze.json','src/statistics/productive_q_words.py','tools/E1112_word_oracle.py']
    value=dict(utc=datetime.now(timezone.utc).isoformat(),before_new_sampling_code=True,derived_TRAIN_only=True,new_fit=False,cohorts=39,phase_seconds=900,output_cap_bytes=134217728,
        primary='cross-line exact word collision with generated words/counts/lengths/firstword, shared >=3word eligibility only',
        bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
    with (R/'data/metadata/E1126_preregistration.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
    print('E1126 registered: fixed-law free-line cross-line collision, 39cohorts')
if __name__=='__main__':main()
