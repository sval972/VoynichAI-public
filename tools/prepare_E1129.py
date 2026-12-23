"""Prospectively register same-marginal shared physical-group extent study."""
import hashlib,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
def main():
    paths=['experiments/E1129_SHARED_WORD_EXTENT_PROTOCOL.md','experiments/20261031_CYCLE6_SHARED_EXTENT_DECISION.md','tools/prepare_E1129.py',
        'results/E1128/manifest.json','results/E1127/manifest.json','results/E1126/manifest.json','data/metadata/E1128_code_freeze.json']
    value=dict(utc=datetime.now(timezone.utc).isoformat(),before_new_shared_count_code_and_joint_densities=True,derived_TRAIN_only=True,new_parameter_fit=False,
        phase_seconds=900,output_cap_bytes=33554432,primary='complete physical-group content: shared versus independent word budgets with identical line marginals',
        bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
    with (R/'data/metadata/E1129_preregistration.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
    print('E1129 registered: shared extent, unchanged NB2line marginals/parameters')
if __name__=='__main__':main()
