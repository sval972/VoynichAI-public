"""E1128 full-line extent comparison; primary unit is bits per line."""
from math import fsum
import random
MODELS=('CONT','WORD','GLYPH');CONTRASTS=('G_over_W','G_over_CONT','W_over_CONT')
def summarize(rows):
    groups=[]
    for group in sorted({r['group'] for r in rows}):
        rs=[r for r in rows if r['group']==group];assert len({r['fold'] for r in rs})==1;n=len(rs);glyphs=sum(r['n_gaps']+1 for r in rs)
        groups.append(dict(group=group,fold=rs[0]['fold'],lines=n,glyphs=glyphs,
            losses={m:fsum(r['score']['losses_bits'][m] for r in rs)/n for m in MODELS},gains={c:fsum(r['score']['gains_bits'][c] for r in rs)/n for c in CONTRASTS},
            per_glyph_losses={m:fsum(r['score']['losses_bits'][m] for r in rs)/glyphs for m in MODELS},per_glyph_gains={c:fsum(r['score']['gains_bits'][c] for r in rs)/glyphs for c in CONTRASTS}))
    n=len(rows);glyphs=sum(r['n_gaps']+1 for r in rows);out=dict(lines=n,glyphs=glyphs,groups=groups,gains={},
        losses={m:dict(equal_group=fsum(g['losses'][m] for g in groups)/len(groups),pooled=fsum(r['score']['losses_bits'][m] for r in rows)/n,
            per_glyph_equal_group=fsum(g['per_glyph_losses'][m] for g in groups)/len(groups),per_glyph_pooled=fsum(r['score']['losses_bits'][m] for r in rows)/glyphs) for m in MODELS})
    rng=random.Random(1128);draws={c:[] for c in CONTRASTS};residual=0.
    for _ in range(2000):
        chosen=[groups[rng.randrange(len(groups))] for _ in groups];means={c:fsum(g['gains'][c] for g in chosen)/len(groups) for c in CONTRASTS}
        residual=max(residual,abs(means['G_over_W']-means['G_over_CONT']+means['W_over_CONT']))
        for c in CONTRASTS:draws[c].append(means[c])
    if residual>1e-9:raise ArithmeticError('Paired budget contrast accounting failed')
    for c in CONTRASTS:
        vs=sorted(draws[c]);entry=dict(equal_group=fsum(g['gains'][c] for g in groups)/len(groups),pooled=fsum(r['score']['gains_bits'][c] for r in rows)/n,
            per_glyph_equal_group=fsum(g['per_glyph_gains'][c] for g in groups)/len(groups),per_glyph_pooled=fsum(r['score']['gains_bits'][c] for r in rows)/glyphs)
        for key,q in (('low',.025),('high',.975)):
            x=1999*q;i=int(x);entry[key]=vs[i]+(x-i)*(vs[i+1]-vs[i])
        out['gains'][c]=entry
    out['max_bootstrap_accounting_residual']=residual;return out
def decision(summaries):
    if len(summaries)!=2:raise ValueError('Both witnesses required')
    if all(s['gains'][c]['equal_group']>.05 and s['gains'][c]['low']>0 for s in summaries for c in ('G_over_W','G_over_CONT')):return 'GLYPH_BUDGET_JOINT_ADVANTAGE'
    if all(s['gains']['G_over_W']['equal_group']<-.05 and s['gains']['G_over_W']['high']<0 and s['gains']['W_over_CONT']['equal_group']>.05 and s['gains']['W_over_CONT']['low']>0 for s in summaries):return 'WORD_BUDGET_JOINT_ADVANTAGE'
    return 'NO_JOINT_BUDGET_WINNER'
