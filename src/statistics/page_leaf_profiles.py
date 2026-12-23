"""Fixed spelling profile dependence across pages; common page marginals."""
import math
from collections import defaultdict
import numpy as np
from src.statistics.persistent_profiles import mixtures

def support(rows):
    groups=defaultdict(lambda:defaultdict(int))
    for r in rows:
        if not r['page'] or not r['group']:raise ValueError('Original page/group identity required')
        groups[r['group']][r['page']]+=1
    multi=sum(len(pages)>=2 for pages in groups.values())
    return dict(groups={g:dict(sorted(p.items())) for g,p in sorted(groups.items())},physical_groups=len(groups),multipage_groups=multi,singlepage_groups=len(groups)-multi,passes=multi>=10)

def evaluate(records,prior):
    if not records:raise ValueError('Original nonempty group')
    bypage=defaultdict(list)
    for r in records:bypage[r['page']].append(r)
    group=mixtures([r['component_logs'] for r in records],prior)['GROUP_STYLE'];pages=[]
    for page,rs in sorted(bypage.items()):
        lp=mixtures([r['component_logs'] for r in rs],prior)['GROUP_STYLE'];pages.append(dict(page=page,lines=len(rs),source_indices=[r['source_index'] for r in rs],conditional_log_probability=lp))
    page=math.fsum(p['conditional_log_probability'] for p in pages);gain=(group-page)/math.log(2)
    if len(pages)==1 and abs(gain)>1e-10:raise ArithmeticError('Single-page marginal identity')
    return dict(GROUP_conditional_log_probability=group,PAGE_conditional_log_probability=page,gain_bits=gain,page_components=pages,singlepage_identity=len(pages)==1)

def bootstrap(groups,seed):
    rng=np.random.Generator(np.random.PCG64(seed));ix=rng.integers(0,len(groups),size=(2000,len(groups)));vs=np.array([g['gain_bits'] for g in groups]);ds=vs[ix].mean(axis=1)
    return dict(indices=ix.tolist(),draws=ds.tolist(),summary=dict(mean=float(vs.mean()),low=float(np.quantile(ds,.025)),high=float(np.quantile(ds,.975)),negative_groups=int(np.sum(vs<0)),singlepage_groups=sum(g['singlepage_identity'] for g in groups),equal_group_bits_per_glyph=math.fsum(g['gain_bits']/g['glyphs'] for g in groups)/len(groups),pooled_bits_per_glyph=math.fsum(vs.tolist())/sum(g['glyphs'] for g in groups)))

def decision(summaries):
    if len(summaries)!=2:raise ValueError('Separate two views')
    if all(s['mean']>.10 and s['low']>0 for s in summaries):return 'LEAF_EXCESS_COHERENCE_SUPPORTED'
    if all(s['mean']<-.10 and s['high']<0 for s in summaries):return 'PAGE_RESET_PREDICTIVE_ADVANTAGE'
    return 'UNRESOLVED_AT_REGISTERED_MARGIN'
