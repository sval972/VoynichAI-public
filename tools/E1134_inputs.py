"""Only E1122derived TRAIN and named E1108conservative edge metadata."""
from tools.E1124_inputs import load,gz,sha,records
VIEWS=('ZL_EVA','IT_EVA')
def verify(packet):
    for p,h in packet['bindings'].items():
        safe='..' not in p.split('/') and ':' not in p and (p.startswith(tuple(f'results/E{i}/' for i in (1108,1122,1133,1134))) or p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/')))
        if not safe:raise ValueError('Raw/protected/image binding refused '+p)
        assert sha(p)==h,p
def inputs(view):
    if view not in VIEWS:raise ValueError('Frozen TRAIN witnesses only')
    path=f'results/E1108/v1/{view}/boundary_eligibility.json.gz';manifest=load('results/E1108/manifest.json');assert sha(path)==manifest['bindings'][path]
    return records(view,load('results/E1122/manifest.json')),gz(path),load('data/metadata/folio_split.json')
