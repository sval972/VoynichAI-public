"""E1127 paired full-line word-memory contrasts on original physical groups."""
from math import fsum
import random
from src.statistics.complete_word_memory import MODELS,CONTRASTS
def summarize(rows):
    groups=[]
    for group in sorted({r['group'] for r in rows}):
        rs=[r for r in rows if r['group']==group];assert len({r['fold'] for r in rs})==1;n=sum(r['n_gaps']+1 for r in rs)
        groups.append(dict(group=group,fold=rs[0]['fold'],lines=len(rs),glyphs=n,
            losses={m:fsum(r['score']['losses_bits'][m] for r in rs)/n for m in MODELS},gains={c:fsum(r['score']['gains_bits'][c] for r in rs)/n for c in CONTRASTS}))
    n=sum(r['n_gaps']+1 for r in rows);out=dict(lines=len(rows),glyphs=n,groups=groups,gains={},
        losses={m:dict(equal_group=fsum(g['losses'][m] for g in groups)/len(groups),pooled=fsum(r['score']['losses_bits'][m] for r in rows)/n) for m in MODELS})
    rng=random.Random(1127);draws={c:[] for c in CONTRASTS};residual=0.
    for _ in range(2000):
        selected=[groups[rng.randrange(len(groups))] for _ in groups];means={c:fsum(g['gains'][c] for g in selected)/len(groups) for c in CONTRASTS}
        residual=max(residual,abs(means['MIX_over_LM']-means['MIX_over_CONT']-means['CONT_over_LM']))
        for c in CONTRASTS:draws[c].append(means[c])
    if residual>1e-9:raise ArithmeticError('Paired contrast conservation failure')
    for c in CONTRASTS:
        vs=sorted(draws[c]);entry=dict(equal_group=fsum(g['gains'][c] for g in groups)/len(groups),pooled=fsum(r['score']['gains_bits'][c] for r in rows)/n)
        for key,q in (('low',.025),('high',.975)):
            x=1999*q;i=int(x);entry[key]=vs[i]+(x-i)*(vs[i+1]-vs[i])
        out['gains'][c]=entry
    out['max_bootstrap_accounting_residual']=residual;return out
def decision(summaries):
    if len(summaries)!=2:raise ValueError('Both witnesses required')
    good=all(s['gains'][c]['equal_group']>.01 and s['gains'][c]['low']>0 for s in summaries for c in ('MIX_over_LM','MIX_over_CONT'))
    return 'MIX_LINE_BENCHMARK_ADVANTAGE' if good else 'FULL_LINE_CRITERION_NOT_MET'
