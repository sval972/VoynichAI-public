"""Exact original TRAIN total amounts, frozen physical folds and constraints."""
from tools.E1137_io import load,gz,sha,inputs,identity,VIEWS,save
from tools.E1124_inputs import partition

def verify(packet):
    for p,h in packet['bindings'].items():
        safe='..' not in p.split('/') and ':' not in p and (p.startswith(tuple(f'results/E{i}/' for i in (1122,1124,1126,1139))) or p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/')))
        if not safe:raise ValueError('Raw/protected/closed source binding refused '+p)
        assert sha(p)==h,p

def fold_sources(view,f,rows):
    fit,target=partition(rows,f);p=f'results/E1124/v1/{view}/model_fold{f}.json.gz';m=load('results/E1124/manifest.json');assert sha(p)==m['bindings'][p];model=gz(p);assert model['fit_source_indices']==[r['source_index'] for r in fit] and model['evaluation_source_indices']==[r['source_index'] for r in target] and set(model['fit_groups']).isdisjoint(model['evaluation_groups'])
    return model['model']['lm'],[(r,{**r['bindings'],p:sha(p)}) for r in target]

def amounts(r):
    N=len(r['stream']);K=len(r['cuts'])+1
    if not 1<=K<=min(64,N) or not N<=256 or N+K-1>4096:raise ValueError('Original N/K outside qualified bounds; no line exclusion')
    return N,K

def fixed(observed,generated):
    a={r['group']:r for r in observed['groups']};b={r['group']:r for r in generated['groups']};assert a.keys()==b.keys()
    for g in a:assert all(a[g][k]==b[g][k] for k in ('lines','words','glyphs','all_pairs'))

def seed(vi,f,rep):return 1139000+1000000*vi+1000*f+rep
