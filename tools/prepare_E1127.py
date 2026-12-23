"""Register fixed complete-word memory contrast before new analysis implementation."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def main():
    paths=['experiments/E1127_COMPLETE_WORD_MEMORY_PROTOCOL.md','experiments/20261031_CYCLE6_CANDIDATE_DECISION.md','tools/prepare_E1127.py',
        'results/E1120/manifest.json','results/E1121/manifest.json','results/E1122/manifest.json','results/E1124/manifest.json','results/E1125/manifest.json','results/E1126/manifest.json',
        'src/statistics/productive_q_words.py','tools/E1112_word_oracle.py']
    value=dict(utc=datetime.now(timezone.utc).isoformat(),before_new_analysis_code=True,derived_TRAIN_only=True,new_fit=False,phase_seconds=900,output_cap_bytes=33554432,
        primary='eligible complete-line MIX versus CONT and LM, fixed empirical mixture and common stopping',
        bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
    with (R/'data/metadata/E1127_preregistration.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
    print('E1127 registered: complete-word memory, full-line densities, unchanged stopping')
if __name__=='__main__':main()
