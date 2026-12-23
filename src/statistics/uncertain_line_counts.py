"""Paired uncertain-line count observations; no token spelling feature."""
from collections import Counter
import math
import numpy as np
from src.statistics.count_cohort_calibration import score,term
from tools.audit_E1141 import quantile
POLICIES=('uncertain-split-v1','uncertain-join-v1')

def validate(e,scope,split):
    g=e['group'];f=e['fold'];locus=e['locus'];page=e['page']
    if split[g]['split']!='train' or page not in split[g]['pages'] or locus.split('.',1)[0]!=page or type(f)is not int or scope['group_folds'].get(g)!=f or g in scope['fit_groups'][str(f)]:raise ValueError('Original TRAIN identity/excluded-fold scope')
    if set(e['policies'])!=set(POLICIES):raise ValueError('Both original policies required')
    for p in POLICIES:
        r=e['policies'][p]
        if type(r['source_index'])is not int or r['source_index']<0 or type(r['tokens'])is not list or not 3<=len(r['tokens'])<=64 or any(type(w)is not str or not w for w in r['tokens']):raise ValueError('Original complete word-count support')

def project(packet,scope,split,audit=False):
    seen=set();ids={p:set() for p in POLICIES};rows={p:[] for p in POLICIES}
    for e in packet['selected']:
        validate(e,scope,split)
        if e['locus'] in seen:raise ValueError('Duplicate original locus')
        seen.add(e['locus'])
        for p in POLICIES:
            r=e['policies'][p];i=r['source_index']
            if i in ids[p]:raise ValueError('Duplicate source identity within policy')
            ids[p].add(i);K=sum(1 for _ in r['tokens']) if audit else len(r['tokens']);rows[p].append(dict(**{k:e[k] for k in ('locus','page','group','fold')},policy=p,source_index=i,K=K,analysis_role='train'))
    excluded=[]
    for e in packet['excluded']:
        if e['locus'] in seen or split[e['group']]['split']!='train' or e['reason']not in ('IDENTICAL_TOKENIZATION','GROUP_OUTSIDE_ORIGINAL_QUERY_FRAME'):raise ValueError('Original disjoint exclusion ledger')
        seen.add(e['locus']);excluded.append(dict(e))
    a,b=[[(r['locus'],r['page'],r['group'],r['fold']) for r in rows[p]] for p in POLICIES]
    if a!=b:raise ValueError('Same paired opportunities')
    groups={r['group']:r['fold'] for r in rows[POLICIES[0]]};sizes={str(f):sum(j==f for j in groups.values()) for f in range(5)};reasons=dict(Counter(e['reason'] for e in excluded));ready=dict(pairs=len(a),groups=len(groups),fold_group_counts=sizes,exclusions=reasons,ready=len(a)==525 and len(groups)==41 and all(n>=3 for n in sizes.values()) and reasons=={'IDENTICAL_TOKENIZATION':682,'GROUP_OUTSIDE_ORIGINAL_QUERY_FRAME':4})
    return dict(rows=rows,excluded=excluded,readiness=ready)

def aggregate(rows,mus,audit=False):
    if audit:
        from tools.E1160_oracle import term as integral
    else:integral=term
    out=[]
    for group in sorted({r['group'] for r in rows}):
        rs=[r for r in rows if r['group']==group];f=rs[0]['fold'];assert all(r['fold']==f for r in rs);xs=[r['K']-3 for r in rs];facts=math.log(math.prod(math.factorial(x) for x in xs)) if audit else math.fsum(math.lgamma(x+1) for x in xs);n=len(xs);s=sum(xs);out.append(dict(group=group,fold=f,n=n,S=s,factorial_log_probability=facts,old_count_log_probability=integral(n,s,mus[str(f)])-facts,source_indices=[r['source_index'] for r in rs],analysis_role='train'))
    # API's historical field name old_count_log_probability contains freshly
    # recomputed proper leaf count densities here, NOT a claimed old source score.
    return out

def bootstrap(groups,mus,seed,audit=False,budget=lambda:None):
    if audit:
        from tools.E1160_oracle import score as measure
    else:measure=score
    by={str(f):sorted([g for g in groups if g['fold']==f],key=lambda g:g['group']) for f in range(5)};rng=np.random.Generator(np.random.PCG64(seed));ix={f:rng.integers(0,len(gs),size=(2000,len(gs))).tolist() for f,gs in by.items()};draws=[]
    for k in range(2000):
        draws.append(measure([by[f][i] for f in by for i in ix[f][k]],mus)['pooled_bits_per_line'])
        if k%25==0:budget()
    low=quantile(draws,.025) if audit else float(np.quantile(draws,.025));high=quantile(draws,.975) if audit else float(np.quantile(draws,.975));return dict(indices=ix,draws=draws,range=dict(low=low,high=high))

def decision(configs):
    if [c['policy'] for c in configs]!=list(POLICIES):raise ValueError('Both fixed original policies in declared order')
    return 'COUNT_HETEROGENEITY_ROBUST_TO_UNCERTAIN_GAPS' if all(c['point']['pooled_bits_per_line']>.05 and c['range']['low']>0 for c in configs) else 'COUNT_ROBUSTNESS_CRITERION_NOT_MET'
