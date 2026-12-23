"""A new D-only evaluation of saved local-typeclass TRAIN outputs; no sampling."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import floor
START='<START>';EOS='<EOS>'

def words(line):
    assert isinstance(line,str) and 0<len(line)<=4096
    ws=line.split(' ');assert len(ws)>=3 and all(ws)
    return ws

def admit(row,split):
    assert split[row['group']]['split']=='train' and row['page'] in split[row['group']]['pages']
    assert type(row['source_index'])is int and type(row['fold'])is int and 0<=row['fold']<5
    ws=words(row['line']);assert len(ws)==row['K'] and sum(map(len,ws))==row['glyphs']
    return {k:row[k] for k in ('source_index','locus','page','group','fold')}

def transitions(line,audit=False):
    if audit:
        units=[START,*line,EOS];return Counter(zip(units,units[1:],units[2:]))
    h=(START,line[0]);c=Counter()
    for x in [*line[1:],EOS]:c[h+(x,)]+=1;h=(h[1],x)
    return c

def measure(line,audit=False):
    ws=words(line);K=len(ws);N=sum(map(len,ws));first=len(ws[0]);last=len(ws[-1])
    inside=N-first-last if audit else sum(len(w) for w in ws[1:-1]);num=first*(K-2)-inside
    return dict(K=K,N=N,first=first,last=last,interior_total=inside,numerator=num,denominator=K-2)

def validate(original,surrogate,audit=False):
    ow=words(original);sw=words(surrogate)
    assert len(ow)==len(sw) and sum(map(len,ow))==sum(map(len,sw)) and original[0]==surrogate[0]
    assert transitions(original,audit)==transitions(surrogate,audit)
    return measure(surrogate,audit)

def support(rows):
    mutable=[r for r in rows if len({F(m['numerator'],m['denominator']) for m in r['samples']})>1]
    n=len(mutable);g=len({r['group'] for r in mutable})
    return dict(lines=len(rows),groups=len({r['group'] for r in rows}),variable_D_lines=n,variable_D_groups=g,ready=n>=100 and g>=10)

def aggregate(rows,rep=None,audit=False):
    groups=defaultdict(list)
    for r in rows:
        m=r['observed'] if rep is None else r['samples'][rep]
        v=F((m['K']-1)*m['first']+m['last']-m['N'],m['K']-2) if audit else F(m['numerator'],m['denominator'])
        groups[r['group']].append(v)
    gs=[]
    for g,vs in sorted(groups.items()):
        total=sum(vs,F(0));mean=total/len(vs)
        gs.append(dict(group=g,lines=len(vs),sum_numerator=total.numerator,sum_denominator=total.denominator,mean_numerator=mean.numerator,mean_denominator=mean.denominator,D=float(mean)))
    whole=sum((F(g['mean_numerator'],g['mean_denominator']) for g in gs),F(0))/len(gs)
    return dict(groups=gs,D=float(whole),numerator=whole.numerator,denominator=whole.denominator)

def quantile(xs,q):
    s=sorted(xs);h=(len(s)-1)*q;i=floor(h);return s[i]+(h-i)*(s[min(i+1,len(s)-1)]-s[i])

def compare(observed,cohorts,audit=False):
    assert len(cohorts)==39
    xs=[c['D'] for c in cohorts]
    if audit:
        import numpy as np
        lo,mid,hi=map(float,np.quantile(xs,[.025,.5,.975]))
    else:lo,mid,hi=(quantile(xs,q) for q in (.025,.5,.975))
    value=observed['D'];flag='NOT_FLAGGED_BY_THIS_CHECK'
    if value>hi and value-mid>.10:flag='UNDER'
    elif value<lo and mid-value>.10:flag='OVER'
    return dict(observed_D=value,low=lo,median=mid,high=hi,observed_minus_median=value-mid,flag=flag)

def decision(configs):
    assert len(configs)==2
    for direction in ('UNDER','OVER'):
        if all(c['flag']==direction for c in configs):return 'LOCAL_COMPOSITION_POSITION_MISMATCH_'+direction
    return 'NO_SAME_DIRECTION_POSITION_MISMATCH'
