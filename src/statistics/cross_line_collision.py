"""E1126 exact collision opportunity accounting and fixed ensemble flags."""
from collections import Counter
from math import fsum
def statistics(lines):
    if not lines:raise ValueError('Nonempty original line opportunities required')
    counters=[];glyphs=0
    for line in lines:
        words=line.split(' ')
        if len(words)<3 or any(not w for w in words):raise ValueError('Complete >=3word lines required')
        counters.append(Counter(words));glyphs+=sum(map(len,words))
    total=Counter();sizes=[]
    for c in counters:total.update(c);sizes.append(sum(c.values()))
    n=sum(sizes);pairs=(n*n-sum(v*v for v in sizes))//2
    equal=(sum(v*v for v in total.values())-sum(sum(v*v for v in c.values()) for c in counters))//2
    if not 0<=equal<=pairs:raise ArithmeticError('Invalid exact cross-line pair accounting')
    return dict(lines=len(lines),words=n,glyphs=glyphs,types=len(total),equal_pairs=equal,all_pairs=pairs,C=equal/pairs if pairs else None,
        mean_words=n/len(lines),mean_glyphs=glyphs/len(lines),R=1-len(total)/n)
def cohort(group_lines):
    groups=[dict(group=g,**statistics(ls)) for g,ls in sorted(group_lines.items())];primary=[g for g in groups if g['C'] is not None]
    if not primary:raise ValueError('At least two-line support required')
    return dict(groups=groups,primary_groups=len(primary),single_line_groups=len(groups)-len(primary),C=fsum(g['C'] for g in primary)/len(primary),
        **{k:fsum(g[k] for g in groups)/len(groups) for k in ('mean_words','mean_glyphs','R')})
def percentile(values,p):
    values=sorted(values);x=(len(values)-1)*p;i=int(x);return values[i] if i==len(values)-1 else values[i]+(x-i)*(values[i+1]-values[i])
def envelope(actual,values):
    if len(values)!=39:raise ValueError('All 39 frozen cohorts required')
    low=percentile(values,.025);high=percentile(values,.975);median=percentile(values,.5)
    return dict(observed=actual,low=low,high=high,median=median,values=values)
def comparison(observed,cohorts):
    out={k:envelope(observed[k],[c[k] for c in cohorts]) for k in ('C','mean_words','mean_glyphs','R')};c=out['C']
    flag='UNDER' if c['observed']>c['high'] and c['observed']-c['median']>.001 else ('OVER' if c['observed']<c['low'] and c['median']-c['observed']>.001 else 'NOT_FLAGGED_BY_THIS_CHECK')
    return dict(flag=flag,reference=out)
def both_views(comparisons):
    if len(comparisons)!=2:raise ValueError('Two separate witnesses required')
    flags=[c['flag'] for c in comparisons]
    return 'SAME_DIRECTION_MISMATCH_'+flags[0] if flags[0] in ('UNDER','OVER') and flags[0]==flags[1] else 'NO_SAME_DIRECTION_MISMATCH'
