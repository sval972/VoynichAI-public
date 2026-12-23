"""Register two charged latent line-extent mechanisms before new kernels/fits."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def main():
    paths=['experiments/E1128_LATENT_LINE_BUDGET_PROTOCOL.md','experiments/20261031_CYCLE6_STOPPING_DECISION.md','tools/prepare_E1128.py',
        'results/E1122/manifest.json','results/E1124/manifest.json','results/E1125/manifest.json','results/E1126/manifest.json','results/E1127/manifest.json',
        'data/metadata/E1125_code_freeze.json','src/statistics/productive_q_words.py','tools/E1112_word_oracle.py']
    value=dict(utc=datetime.now(timezone.utc).isoformat(),before_new_count_kernel_code_and_budget_fits=True,derived_TRAIN_only=True,new_fits='two budget means only, unchanged character law',
        phase_seconds=900,output_cap_bytes=33554432,primary='proper complete eligible line: typed glyph budget versus word-event budget, fixed NB2family',
        bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
    with (R/'data/metadata/E1128_preregistration.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
    print('E1128 registered: latent glyph versus word extent, full-line probabilities')
if __name__=='__main__':main()
