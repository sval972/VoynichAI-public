"""Only frozen E1128derived TRAIN counts/fullscores; no raw source follow-through."""
from fractions import Fraction as F
from tools.E1124_inputs import load,gz,sha
def permitted_binding(p):
    p=p.replace('\\','/')
    return '..' not in p.split('/') and ':' not in p and (p.startswith(tuple(f'results/E{i}/' for i in (1126,1127,1128,1129))) or p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/')))
def verify(packet):
    for p,h in packet['bindings'].items():
        if not permitted_binding(p):raise ValueError('Unregistered raw/protected binding refused: '+p)
        assert sha(p)==h,p
def records(view,manifest):
    if view not in ('ZL_EVA','IT_EVA'):raise ValueError('Frozen TRAINwitness required')
    prefix=f'results/E1128/v1/{view}/fold';paths=sorted(p for p in manifest['bindings'] if p.startswith(prefix) and '/evaluation_' in p and p.endswith('.json.gz'))
    rows=[];seen=set();fits={};groups={}
    for p in paths:
        assert sha(p)==manifest['bindings'][p];r=gz(p);fold=r['fold'];fp=f'results/E1128/v1/{view}/fit_fold{fold}.json'
        assert fold in range(5) and f'/fold{fold}/' in p and r['source_index'] not in seen;seen.add(r['source_index'])
        assert r['fit_path']==fp and r['fit_sha256']==sha(fp)==manifest['bindings'][fp]
        if fold not in fits:fits[fold]=load(fp)
        fit=fits[fold];assert r['group'] in fit['evaluation_groups'] and r['group'] not in fit['fit_groups']
        assert r['source_index'] in fit['evaluation_source_indices'] and r['source_index'] not in fit['fit_source_indices']
        assert groups.setdefault(r['group'],fold)==fold and 3<=r['k']<=r['l']==r['n_gaps']+1
        mu=F(fit['WORD']['mu']);beta=2/mu;assert mu>0 and F(fit['WORD']['p'])==beta/(beta+1) and fit['WORD']['shape']==2
        rows.append({**{k:r[k] for k in ('source_index','locus','page','group','fold','n_gaps')},'k':r['k'],'l':r['l'],
            'full_log':r['score']['eligible_log_probabilities']['WORD'],'count_log':r['score']['budget_prior_logs']['WORD'],
            'mu':str(mu),'original_path':p,'original_sha256':sha(p),'fit_path':fp,'fit_sha256':sha(fp)})
    assert len(rows)==(682 if view=='ZL_EVA' else 1575) and len(groups)==(43 if view=='ZL_EVA' else 45) and set(fits)==set(range(5))
    return sorted(rows,key=lambda r:r['source_index'])
def grouped(rows):
    result={}
    for r in rows:result.setdefault(r['group'],[]).append(r)
    for rs in result.values():
        if len({r['fold'] for r in rs})!=1 or len({r['mu'] for r in rs})!=1 or len({r['source_index'] for r in rs})!=len(rs):raise ValueError('Same frozen prior/fold and distinct identities perphysicalgroup required')
    return {g:sorted(rs,key=lambda r:r['source_index']) for g,rs in sorted(result.items())}
