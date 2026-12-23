"""E1124 per-glyph joint line scores and frozen symmetric decision."""
from math import fsum,log
import random
COMPONENTS=('full','glyph','mask');MODELS=('RESET','CONTINUOUS')

def line_score(reset,prediction,continuous):
    logs={'RESET':dict(full=reset['log_numerator'],glyph=reset['log_numerator']-reset['log_probability'],mask=reset['log_probability']),
        'CONTINUOUS':dict(full=continuous['log_numerator'],glyph=prediction['log_partition'],mask=continuous['log_probability'])}
    losses={m:{c:-v/log(2) for c,v in d.items()} for m,d in logs.items()}
    gains={c:losses['RESET'][c]-losses['CONTINUOUS'][c] for c in COMPONENTS}
    residual=gains['full']-gains['glyph']-gains['mask']
    if abs(residual)>1e-9:raise ArithmeticError('Full/glyph/mask accounting failure')
    calibration={m:{k:v[k] for k in ('brier_sum','expected_words','actual_words','count_squared_error','count_bias')} for m,v in (('RESET',reset),('CONTINUOUS',continuous))}
    return dict(log_probabilities=logs,losses_bits=losses,gains_bits=gains,calibration=calibration,accounting_residual=residual)

def summarize(rows):
    if not rows:raise ValueError('Nonempty held-fold rows required')
    groups=[]
    for group in sorted({r['group'] for r in rows}):
        rs=[r for r in rows if r['group']==group]
        if len({r['fold'] for r in rs})!=1:raise ValueError('Physical group crosses folds')
        n=sum(r['n_gaps']+1 for r in rs);ng=n-len(rs)
        losses={m:{c:fsum(r['score']['losses_bits'][m][c] for r in rs)/n for c in COMPONENTS} for m in MODELS}
        gains={c:fsum(r['score']['gains_bits'][c] for r in rs)/n for c in COMPONENTS}
        calibration={m:dict(brier=fsum(r['score']['calibration'][m]['brier_sum'] for r in rs)/ng,
            count_mse=fsum(r['score']['calibration'][m]['count_squared_error'] for r in rs)/len(rs),
            count_bias=fsum(r['score']['calibration'][m]['count_bias'] for r in rs)/len(rs)) for m in MODELS}
        groups.append(dict(group=group,fold=rs[0]['fold'],lines=len(rs),glyphs=n,gaps=ng,losses=losses,gains=gains,calibration=calibration))
    n=sum(r['n_gaps']+1 for r in rows);ng=n-len(rows)
    out=dict(lines=len(rows),glyphs=n,gaps=ng,groups=groups,gains={},
        group_losses={m:{c:fsum(g['losses'][m][c] for g in groups)/len(groups) for c in COMPONENTS} for m in MODELS},
        pooled_losses={m:{c:fsum(r['score']['losses_bits'][m][c] for r in rows)/n for c in COMPONENTS} for m in MODELS},
        calibration={m:{k:fsum(g['calibration'][m][k] for g in groups)/len(groups) for k in ('brier','count_mse','count_bias')} for m in MODELS},
        pooled_calibration={m:dict(brier=fsum(r['score']['calibration'][m]['brier_sum'] for r in rows)/ng,
            count_mse=fsum(r['score']['calibration'][m]['count_squared_error'] for r in rows)/len(rows),
            count_bias=fsum(r['score']['calibration'][m]['count_bias'] for r in rows)/len(rows)) for m in MODELS})
    rng=random.Random(1124);samples={c:[] for c in COMPONENTS};residual=0.
    for _ in range(2000):
        chosen=[groups[rng.randrange(len(groups))] for _ in groups];means={c:fsum(g['gains'][c] for g in chosen)/len(groups) for c in COMPONENTS}
        residual=max(residual,abs(means['full']-means['glyph']-means['mask']))
        for c in COMPONENTS:samples[c].append(means[c])
    if residual>1e-9:raise ArithmeticError('Paired component draws fail conservation')
    for c in COMPONENTS:
        vs=sorted(samples[c]);entry=dict(equal_group=fsum(g['gains'][c] for g in groups)/len(groups),pooled=fsum(r['score']['gains_bits'][c] for r in rows)/n)
        for key,q in (('low',.025),('high',.975)):
            x=1999*q;i=int(x);entry[key]=vs[i]+(x-i)*(vs[i+1]-vs[i])
        out['gains'][c]=entry
    out['max_bootstrap_accounting_residual']=residual
    return out

def decision(summaries):
    if len(summaries)!=2:raise ValueError('Both separate witnesses required')
    def qualifies(s,d):
        f=s['gains']['full'];mask=s['gains']['mask']['equal_group'];cal=s['calibration']
        full=f['equal_group']>.01 and f['low']>0 if d==1 else f['equal_group']<-.01 and f['high']<0
        return full and d*mask>0 and d*(cal['RESET']['count_mse']-cal['CONTINUOUS']['count_mse'])>0
    if all(qualifies(s,1) for s in summaries):return 'CONTINUOUS_JOINT_ADVANTAGE'
    if all(qualifies(s,-1) for s in summaries):return 'RESET_JOINT_ADVANTAGE'
    return 'NO_JOINT_WINNER'
