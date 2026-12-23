"""Register count-free native mask question before graph implementation."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def main():
    paths=['experiments/E1122_COUNT_FREE_GAP_STATE_PROTOCOL.md','tools/prepare_E1122.py',
        'results/E1120/manifest.json','results/E1121/manifest.json','data/metadata/E1121_code_freeze.json',
        'src/statistics/empirical_mask_ablation.py','tools/E1121_lm_oracle.py','tools/E1112_word_oracle.py',
        'reports/RESEARCH_CYCLE4_SYNTHESIS_20261027.md']
    value=dict(utc=datetime.now(timezone.utc).isoformat(),before_new_analysis_code=True,derived_TRAIN_only=True,
        held_word_count_not_input=True,phase_seconds=900,output_cap_bytes=134217728,
        bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
    with (R/'data/metadata/E1122_preregistration.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
    print('E1122 registered; all masks/counts predicted from glyphs, no new outcomes/code yet')
if __name__=='__main__':main()
