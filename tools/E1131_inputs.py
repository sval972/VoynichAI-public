"""Frozen derived TRAIN identities and explicitly named model/fit artifacts."""
from fractions import Fraction
from tools.E1124_inputs import load,gz,sha,records,partition
MODELS=('INDEP_WORD','SHARED_WORD');VIEWS=('ZL_EVA','IT_EVA')
def verify(packet):
    for p,h in packet['bindings'].items():
        safe='..' not in p.split('/') and ':' not in p and (p.startswith(tuple(f'results/E{i}/' for i in (1122,1124,1126,1128,1129,1131))) or p.startswith(('data/metadata/','experiments/','reports/','logs/','tools/','src/','tests/')))
        if not safe:raise ValueError('Raw/protected/closed source binding refused '+p)
        assert sha(p)==h,p
def named(p,manifest,compressed=False):
    assert p in manifest['bindings'] and sha(p)==manifest['bindings'][p],p
    return gz(p) if compressed else load(p)
def inputs(view,fold,rows):
    fit,target=partition(rows,fold);cp=f'results/E1124/v1/{view}/model_fold{fold}.json.gz';fp=f'results/E1128/v1/{view}/fit_fold{fold}.json';kp=f'results/E1128/v1/{view}/kernel_fold{fold}.json.gz'
    c=named(cp,load('results/E1124/manifest.json'),True);f=named(fp,load('results/E1128/manifest.json'));kernel=named(kp,load('results/E1128/manifest.json'),True)
    assert c['fit_source_indices']==f['fit_source_indices']==[r['source_index'] for r in fit]
    assert c['evaluation_source_indices']==f['evaluation_source_indices']==[r['source_index'] for r in target]
    assert kernel['fit_path']==fp and kernel['fit_sha256']==sha(fp) and f['WORD']['shape']==2
    groups={}
    for r in sorted(target,key=lambda r:r['source_index']):groups.setdefault(r['group'],[]).append({k:r[k] for k in ('source_index','locus','page','group','fold')})
    assert len({r['group'] for r in fit}&groups.keys())==0
    return dict(snapshot=c['model']['lm'],mu=float(Fraction(f['WORD']['mu'])),mu_exact=f['WORD']['mu'],groups=dict(sorted(groups.items())),kernel=kernel['kernel'],bindings={p:sha(p) for p in (cp,fp,kp)})
def seed(vi,mi,fold,rep):return 1131000+1000000*vi+100000*mi+1000*fold+rep
