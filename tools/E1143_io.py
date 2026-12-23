"""Frozen parameter-only profile access; no original metadata or old cohorts."""
from fractions import Fraction as F
from tools.E1137_io import load,gz,sha,inputs,identity,VIEWS,save
from tools.E1131_inputs import inputs as base

def allowed(p):
    if '..' in p.split('/') or ':' in p:return False
    if p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/')):return True
    if p.startswith(tuple(f'results/E{i}/' for i in (1122,1124,1128,1143))):return True
    if p in tuple(f'results/E{i}/manifest.json' for i in (1126,1141,1142)):return True
    if p in tuple(f'results/E{i}/v1/{v}/observed.json' for i in (1126,1141) for v in VIEWS):return True
    return p in tuple(f'results/E1142/v1/{v}/fold{f}/fit.json.gz' for v in VIEWS for f in range(5))

def verify(packet):
    for p,h in packet['bindings'].items():
        if not allowed(p):raise ValueError('Closed/protected source refused '+p)
        assert sha(p)==h,p

def spec(view,fold,rows):
    x=base(view,fold,rows);p=f'results/E1142/v1/{view}/fold{fold}/fit.json.gz';manifest=load('results/E1142/manifest.json');assert allowed(p) and sha(p)==manifest['bindings'][p];fit=gz(p)
    assert x['bindings']==fit['bindings'] and fit['target_labels_supplied'] is False
    fit_indices=[r['source_index'] for r in rows if r['fold']!=fold];eval_indices=[r['source_index'] for r in rows if r['fold']==fold]
    assert fit_indices==fit['fit_source_indices'] and eval_indices==fit['evaluation_source_indices']
    by={r['source_index']:r for r in rows};x['source_bindings']={r['source_index']:by[r['source_index']]['bindings'] for rs in x['groups'].values() for r in rs};x['profiles']=fit['fit']['models'];x['prior']=str(F(fit['fit']['prior_A_exact']));x['bindings'][p]=sha(p)
    return x

def seeds(vi,fold,rep):return tuple(n+1000000*vi+1000*fold+rep for n in (1143000,1243000,1343000))

def pinned_observed(view):
    out={}
    for i,key in ((1126,'C'),(1141,'D')):
        p=f'results/E{i}/v1/{view}/observed.json';assert sha(p)==load(f'results/E{i}/manifest.json')['bindings'][p];out[key]=load(p)
    return out
