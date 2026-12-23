"""E1129 equal-physical-group full joint extent score and component accounting."""
from math import fsum
import random
from src.statistics.shared_word_extent import MODELS,COMPONENTS
def summarize(rows):
    if not rows:raise ValueError('Original nonempty physical groups required')
    groups=[]
    for r in sorted(rows,key=lambda r:r['group']):
        n=r['lines'];g=r['glyphs'];score=r['score']
        if n<=0 or g<n:raise ValueError('Original positive line/glyph opportunities required')
        groups.append(dict(group=r['group'],fold=r['fold'],lines=n,glyphs=g,
            gains={c:score['gains_bits'][c]/n for c in COMPONENTS},per_glyph_gains={c:score['gains_bits'][c]/g for c in COMPONENTS},
            losses={m:score['losses_bits'][m]/n for m in MODELS}))
    if len({g['group'] for g in groups})!=len(groups):raise ValueError('Exactly one result peroriginalgroup required')
    n=sum(r['lines'] for r in rows);ng=sum(r['glyphs'] for r in rows);out=dict(lines=n,glyphs=ng,groups=groups,gains={},
        losses={m:dict(equal_group=fsum(g['losses'][m] for g in groups)/len(groups),pooled=fsum(r['score']['losses_bits'][m] for r in rows)/n) for m in MODELS})
    rng=random.Random(1129);draws={c:[] for c in COMPONENTS};residual=0.
    for _ in range(2000):
        chosen=[groups[rng.randrange(len(groups))] for _ in groups];means={c:fsum(g['gains'][c] for g in chosen)/len(groups) for c in COMPONENTS}
        residual=max(residual,abs(means['full']-means['total']-means['allocation']))
        for c in COMPONENTS:draws[c].append(means[c])
    if residual>1e-9:raise ArithmeticError('Paired count-component conservation failed')
    for c in COMPONENTS:
        vs=sorted(draws[c]);entry=dict(equal_group=fsum(g['gains'][c] for g in groups)/len(groups),pooled=fsum(r['score']['gains_bits'][c] for r in rows)/n,
            per_glyph_equal_group=fsum(g['per_glyph_gains'][c] for g in groups)/len(groups),per_glyph_pooled=fsum(r['score']['gains_bits'][c] for r in rows)/ng)
        for key,q in (('low',.025),('high',.975)):
            x=1999*q;i=int(x);entry[key]=vs[i]+(x-i)*(vs[i+1]-vs[i])
        out['gains'][c]=entry
    out['max_bootstrap_accounting_residual']=residual;return out
def decision(summaries):
    if len(summaries)!=2:raise ValueError('Both witnesses required')
    if all(s['gains']['full']['equal_group']>.05 and s['gains']['full']['low']>0 for s in summaries):return 'SHARED_JOINT_ADVANTAGE'
    if all(s['gains']['full']['equal_group']<-.05 and s['gains']['full']['high']<0 for s in summaries):return 'INDEPENDENT_JOINT_ADVANTAGE'
    return 'NO_JOINT_EXTENT_WINNER'
