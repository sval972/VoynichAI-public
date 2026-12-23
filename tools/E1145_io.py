"""Only old GLOBAL/count TRAIN inputs, never profile/metadata/closed cohorts."""
from tools.E1137_io import load,gz,sha,inputs,identity,VIEWS,save
from tools.E1131_inputs import inputs as old_spec

def allowed(p):
    if '..' in p.split('/') or ':' in p:return False
    if p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/')):return True
    if p.startswith(tuple(f'results/E{i}/' for i in (1122,1124,1128,1145))):return True
    return p in ('results/research_cycle9/manifest.json','results/E1141/manifest.json',*(f'results/E1141/v1/{v}/observed.json' for v in VIEWS))

def verify(packet):
    for p,h in packet['bindings'].items():
        if not allowed(p):raise ValueError('Closed/protected source refused '+p)
        assert sha(p)==h,p

def spec(view,f,rows):
    x=old_spec(view,f,rows);by={r['source_index']:r for r in rows};x['source_bindings']={r['source_index']:by[r['source_index']]['bindings'] for rs in x['groups'].values() for r in rs};x['fit']=[r for r in rows if r['fold']!=f];return x

def observed(view):
    p=f'results/E1141/v1/{view}/observed.json';assert sha(p)==load('results/E1141/manifest.json')['bindings'][p];return load(p)
