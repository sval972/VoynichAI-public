"""Exact ordered two-word cross-line collisions, not single-word C or D."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from src.statistics.local_composition_position import transitions,admit,words

def validate(original,sample,audit=False):
    a,b=words(original),words(sample)
    assert len(a)==len(b) and len(original)==len(sample) and original[0]==sample[0]
    assert transitions(original,audit)==transitions(sample,audit)
    return True

def statistics(lines,audit=False):
    assert lines
    counts=[];sizes=[]
    for line in lines:
        ws=words(line);pp=[(ws[i],ws[i+1]) for i in range(len(ws)-1)];counts.append(Counter(pp));sizes.append(len(pp))
    if audit:
        earlier=Counter();previous=0;equal=0;opportunities=0
        for c,n in zip(counts,sizes):
            for pair,k in c.items():equal+=k*earlier[pair]
            opportunities+=n*previous;earlier.update(c);previous+=n
    else:
        total=Counter()
        for c in counts:total.update(c)
        equal=(sum(n*n for n in total.values())-sum(sum(n*n for n in c.values()) for c in counts))//2
        opportunities=(sum(sizes)**2-sum(n*n for n in sizes))//2
    assert 0<=equal<=opportunities
    return dict(lines=len(lines),pair_windows=sum(sizes),equal_pairs=equal,all_pairs=opportunities,C2=str(F(equal,opportunities)) if opportunities else None)

def cohort(group_lines,audit=False):
    gg=[dict(group=g,**statistics(lines,audit)) for g,lines in sorted(group_lines.items())];primary=[g for g in gg if g['C2'] is not None];assert primary
    return dict(groups=gg,primary_groups=len(primary),single_line_groups=len(gg)-len(primary),C2=str(sum((F(g['C2']) for g in primary),F(0))/len(primary)))

def support(cohorts):
    assert len(cohorts)==39
    ids=[g['group'] for g in cohorts[0]['groups']]
    assert all([g['group'] for g in c['groups']]==ids for c in cohorts)
    mutable=[];windows=0
    for i,g in enumerate(cohorts[0]['groups']):
        assert all(c['groups'][i]['all_pairs']==g['all_pairs'] and c['groups'][i]['pair_windows']==g['pair_windows'] for c in cohorts)
        if len({c['groups'][i]['C2'] for c in cohorts})>1:mutable.append(g['group']);windows+=g['pair_windows']
    return dict(groups=len(ids),mutable_groups=mutable,mutable_group_count=len(mutable),pair_windows_in_mutable_groups=windows,ready=len(mutable)>=10 and windows>=1000)

def q(xs,p):
    ss=sorted(xs);x=(len(ss)-1)*p;i=x.numerator//x.denominator;a=x-i
    return ss[i] if a==0 else ss[i]*(1-a)+ss[i+1]*a
def compare(original,cohorts):
    xs=[F(c['C2']) for c in cohorts];value=F(original['C2']);low,mid,high=[q(xs,p) for p in (F(1,40),F(1,2),F(39,40))]
    flag='UNDER' if value>high and value-mid>F(1,10000) else 'OVER' if value<low and mid-value>F(1,10000) else 'NOT_FLAGGED'
    return dict(observed=str(value),lower=str(low),median=str(mid),upper=str(high),gap=str(value-mid),observed_per1000=float(value*1000),lower_per1000=float(low*1000),median_per1000=float(mid*1000),upper_per1000=float(high*1000),gap_per1000=float((value-mid)*1000),flag=flag)
def decision(configs):
    flags=[c['flag'] for c in configs.values()]
    return 'LOCAL_COMPOSITION_PHRASE_MISMATCH_'+flags[0] if len(flags)==2 and flags[0]==flags[1] and flags[0] in ('UNDER','OVER') else 'NO_SAME_DIRECTION_PHRASE_MISMATCH'
