"""Frozen common-selection score aggregation with paired component accounting."""
from math import fsum
import random
COMPONENTS=('full','selection','conditional')
def summarize(rows):
    groups=[]
    for group in sorted({r['group'] for r in rows}):
        rs=[r for r in rows if r['group']==group];assert len({r['fold'] for r in rs})==1;n=sum(r['n_gaps']+1 for r in rs)
        groups.append(dict(group=group,fold=rs[0]['fold'],lines=len(rs),glyphs=n,gains={c:fsum(r['score']['gains_bits'][c] for r in rs)/n for c in COMPONENTS},
            losses={m:fsum(r['score']['conditional_losses_bits'][m] for r in rs)/n for m in ('RESET','CONTINUOUS')}))
    n=sum(r['n_gaps']+1 for r in rows);out=dict(lines=len(rows),glyphs=n,groups=groups,gains={},
        losses={m:dict(equal_group=fsum(g['losses'][m] for g in groups)/len(groups),pooled=fsum(r['score']['conditional_losses_bits'][m] for r in rows)/n) for m in ('RESET','CONTINUOUS')})
    rng=random.Random(1125);draws={c:[] for c in COMPONENTS};residual=0.
    for _ in range(2000):
        chosen=[groups[rng.randrange(len(groups))] for _ in groups];values={c:fsum(g['gains'][c] for g in chosen)/len(groups) for c in COMPONENTS}
        residual=max(residual,abs(values['conditional']-values['full']-values['selection']))
        for c in COMPONENTS:draws[c].append(values[c])
    if residual>1e-9:raise ArithmeticError('Paired selected/full/correction conservation failed')
    for c in COMPONENTS:
        vs=sorted(draws[c]);entry=dict(equal_group=fsum(g['gains'][c] for g in groups)/len(groups),pooled=fsum(r['score']['gains_bits'][c] for r in rows)/n)
        for key,q in (('low',.025),('high',.975)):
            x=1999*q;i=int(x);entry[key]=vs[i]+(x-i)*(vs[i+1]-vs[i])
        out['gains'][c]=entry
    out['max_bootstrap_accounting_residual']=residual;return out
def decision(summaries):
    if len(summaries)!=2:raise ValueError('Both witnesses required')
    gs=[s['gains']['conditional'] for s in summaries]
    if all(g['equal_group']>.01 and g['low']>0 for g in gs):return 'CONT_RETAINS_ELIGIBLE_ADVANTAGE'
    if all(g['equal_group']<-.01 and g['high']<0 for g in gs):return 'RESET_ELIGIBLE_ADVANTAGE'
    return 'NEITHER_FROZEN_MARGIN'
