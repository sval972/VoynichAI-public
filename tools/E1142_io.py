"""Explicit metadata/source allowlist and reused stronger baseline/fold inputs."""
from tools.E1140_io import load,gz,sha,inputs,identity,fold_spec,group_baselines,VIEWS,save

def verify(packet):
    special=('results/E007/v1/results.json','results/E007/v1/metadata_loci.jsonl.gz','results/E030/v1/results.json')
    for p,h in packet['bindings'].items():
        safe='..' not in p.split('/') and ':' not in p and (p in special or p.startswith(tuple(f'results/E{i}/' for i in (1122,1124,1128,1129,1142))) or p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/')))
        if not safe:raise ValueError('Raw/processed/private/protected/closed source refused '+p)
        assert sha(p)==h,p
