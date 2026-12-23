"""Frozen original TRAIN identities, excluded-fold rows and baseline scores."""
from tools.E1137_io import load,gz,sha,inputs,identity,VIEWS,save
from tools.E1124_inputs import partition

def verify(packet):
    for p,h in packet['bindings'].items():
        safe='..' not in p.split('/') and ':' not in p and (p.startswith(tuple(f'results/E{i}/' for i in (1122,1124,1136,1137,1138))) or p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/')))
        if not safe:raise ValueError('Forbidden raw/protected source binding '+p)
        assert sha(p)==h,p

def fold(view,number,rows):
    manifest=load('results/E1124/manifest.json');p=f'results/E1124/v1/{view}/model_fold{number}.json.gz';assert sha(p)==manifest['bindings'][p];model=gz(p);fit,target=partition(rows,number);assert [r['source_index'] for r in fit]==model['fit_source_indices'] and [r['source_index'] for r in target]==model['evaluation_source_indices'];assert set(model['fit_groups']).isdisjoint(model['evaluation_groups'])
    out=[]
    for r in target:
        ep=f'results/E1124/v1/{view}/fold{number}/evaluation_{r["source_index"]}.json.gz';assert sha(ep)==manifest['bindings'][ep];e=gz(ep);assert identity(r)=={k:e[k] for k in identity(r)} and ''.join(e['observed_spaced_line'])==r['original_line'];out.append((r,e['direct_continuous_full_log_probability'],{**r['bindings'],p:sha(p),ep:sha(ep)}))
    return model['model']['lm'],out
