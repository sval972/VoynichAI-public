"""Exact linked frozen parameters; no raw corpus or fitting operations."""
from tools.E1124_inputs import load,gz,sha
def parameters(view,fold,fit,target):
    cp=f'results/E1124/v1/{view}/model_fold{fold}.json.gz';c=gz(cp);rp=c['reset_model_path'];r=load(rp);wp=r['original_model_path'];w=gz(wp)
    assert c['reset_model_sha256']==sha(rp) and r['original_model_sha256']==c['reset_prior_sha256']==sha(wp)
    assert c['reset_prior_path']==wp
    assert c['fit_source_indices']==[r['source_index'] for r in fit] and c['evaluation_source_indices']==[r['source_index'] for r in target]
    assert set(w['fit_source_indices'])=={r['source_index'] for r in fit} and set(w['evaluation_source_indices'])=={r['source_index'] for r in target}
    assert {r['group'] for r in fit}.isdisjoint({r['group'] for r in target})
    return dict(continuous=c['model']['lm'],word=w['word']['prior']['lm'],rho=r['rho'],targets=r['lm']['target_q'],bindings={p:sha(p) for p in (cp,rp,wp)})
def seed(view_index,model_index,fold,rep):return 1126000+1000000*view_index+100000*model_index+1000*fold+rep
