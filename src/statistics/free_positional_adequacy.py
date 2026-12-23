"""One first-minus-interior statistic and generated-word exchangeability check."""
from collections import Counter
from math import fsum
from src.statistics.cross_line_collision import envelope

def position(line):
    words=line.split(' ')
    if len(words)<3 or any(not w for w in words):raise ValueError('Complete >=3word line')
    sizes=list(map(len,words));n=len(words)-2;inside=sum(sizes[1:-1]);numerator=n*sizes[0]-inside
    return dict(words=len(words),glyphs=sum(sizes),first_length=sizes[0],interior_total=inside,interior_count=n,numerator=numerator,denominator=n,D=numerator/n)

def permute(line,rng):
    words=line.split(' ')
    if len(words)<3 or any(not w for w in words):raise ValueError('Complete >=3word line')
    order=list(range(len(words)))
    for i in range(len(order)-1,0,-1):j=rng.randrange(i+1);order[i],order[j]=order[j],order[i]
    new=' '.join(words[i] for i in order);assert Counter(new.split(' '))==Counter(words)
    return new,order

def cohort(group_statistics):
    groups=[]
    for g,rs in sorted(group_statistics.items()):
        if not rs:raise ValueError('Original nonempty line opportunities')
        groups.append(dict(group=g,lines=len(rs),words=sum(r['words'] for r in rs),glyphs=sum(r['glyphs'] for r in rs),D=fsum(r['D'] for r in rs)/len(rs),mean_first=fsum(r['first_length'] for r in rs)/len(rs),mean_interior=fsum(r['interior_total']/r['interior_count'] for r in rs)/len(rs)))
    assert groups
    return dict(groups=groups,D=fsum(g['D'] for g in groups)/len(groups),mean_first=fsum(g['mean_first'] for g in groups)/len(groups),mean_interior=fsum(g['mean_interior'] for g in groups)/len(groups))

def compare(observed,cohorts):
    e=envelope(observed['D'],[c['D'] for c in cohorts]);flag='UNDER' if e['observed']>e['high'] and e['observed']-e['median']>.10 else ('OVER' if e['observed']<e['low'] and e['median']-e['observed']>.10 else 'NOT_FLAGGED_BY_THIS_CHECK')
    return dict(flag=flag,D=e)

def decision(configurations):
    assert len(configurations)==2
    good=all(x['BASE']['flag']=='NOT_FLAGGED_BY_THIS_CHECK' and x['SYM']['flag']=='UNDER' and x['BASE']['D']['median']-x['SYM']['D']['median']>.10 for x in configurations)
    return 'LOCAL_CONTEXT_ONSET_CHECK_SUPPORTED' if good else 'POSITIONAL_CRITERION_NOT_MET'
