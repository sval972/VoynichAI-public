"""Frozen TRAIN originals, exact common count law and physical-fold alignment."""
from tools.E1137_io import load,gz,sha,inputs,identity,VIEWS,save
from tools.E1124_inputs import partition
from tools.E1133_inputs import group_baselines

def verify(packet):
    for p,h in packet['bindings'].items():
        safe='..' not in p.split('/') and ':' not in p and (p.startswith(tuple(f'results/E{i}/' for i in (1122,1124,1128,1129,1140))) or p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/')))
        if not safe:raise ValueError('Raw/protected/closed source binding refused '+p)
        assert sha(p)==h,p

def named(p,m):
    assert sha(p)==m['bindings'][p],p
    return gz(p) if p.endswith('.gz') else load(p)

def fold_spec(view,f,rows):
    fit,target=partition(rows,f);m24=load('results/E1124/manifest.json');m28=load('results/E1128/manifest.json');cp=f'results/E1124/v1/{view}/model_fold{f}.json.gz';kp=f'results/E1128/v1/{view}/kernel_fold{f}.json.gz';model=named(cp,m24);kernel=named(kp,m28);fitp=kernel['fit_path'];fitmeta=named(fitp,m28);assert sha(fitp)==kernel['fit_sha256']
    assert model['fit_source_indices']==fitmeta['fit_source_indices']==[r['source_index'] for r in fit] and model['evaluation_source_indices']==fitmeta['evaluation_source_indices']==[r['source_index'] for r in target];assert set(model['fit_groups']).isdisjoint(model['evaluation_groups']);out=[]
    for r in target:
        K=len(r['cuts'])+1
        if K>64:raise ValueError('Frozen64word bound; no drop/expansion')
        ep=f'results/E1124/v1/{view}/fold{f}/evaluation_{r["source_index"]}.json.gz';e=named(ep,m24);assert identity(r)=={k:e[k] for k in identity(r)} and ''.join(e['observed_spaced_line'])==r['original_line'];assert K<len(kernel['word_count_logs']) and kernel['word_count_logs'][K] is not None
        out.append((r,dict(GLOBAL_raw_log_probability=e['direct_continuous_full_log_probability'],GLOBAL_count_log_probability=kernel['word_count_logs'][K],bindings={**r['bindings'],cp:sha(cp),kp:sha(kp),fitp:sha(fitp),ep:sha(ep)})))
    return dict(snapshot=model['model']['lm'],fit=fit,target=out,bindings={p:sha(p) for p in (cp,kp,fitp)})
