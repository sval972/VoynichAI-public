"""Binary within-word nonconstant squares; no wordlist, fit or source access."""
from fractions import Fraction as F
from src.statistics.local_composition_phrase import admit,validate,q

def hit(word,audit=False):
    n=len(word)
    if n<6:return False
    run=[1]*n
    for i in range(n-2,-1,-1):
        if word[i]==word[i+1]:run[i]=1+run[i+1]
    if audit:
        for h in range(3,n//2+1):
            matching=0
            for i in range(n-h-1,-1,-1):
                matching=matching+1 if word[i]==word[i+h] else 0
                if matching>=h and run[i]<h:return True
    else:
        for i in range(n-5):
            for h in range(3,(n-i)//2+1):
                if run[i]<h and word[i:i+h]==word[i+h:i+2*h]:return True
    return False

def cohort(groups,audit=False):
    result=[]
    for group,records in sorted(groups.items()):
        lines=[];H=0;W=0
        for r in sorted(records,key=lambda r:r['source_index']):
            ws=r['line'].split(' ');assert ws and all(ws);hits=[hit(w,audit) for w in ws];hh=sum(hits);H+=hh;W+=len(ws)
            lines.append(dict(source_index=r['source_index'],words=len(ws),word_hits=hits,hits=hh))
        assert W>0;result.append(dict(group=group,words=W,hits=H,T=str(F(H,W)),lines=lines))
    assert result
    return dict(groups=result,T=str(sum((F(g['T']) for g in result),F(0))/len(result)),pooled_hits=sum(g['hits'] for g in result),pooled_words=sum(g['words'] for g in result))

def support(cohorts):
    assert len(cohorts)==39;ids=[g['group'] for g in cohorts[0]['groups']];mutable=[];W=0
    assert all([g['group'] for g in c['groups']]==ids for c in cohorts)
    for i,g in enumerate(cohorts[0]['groups']):
        assert all(c['groups'][i]['words']==g['words'] and [(r['source_index'],r['words']) for r in c['groups'][i]['lines']]==[(r['source_index'],r['words']) for r in g['lines']] for c in cohorts)
        if len({c['groups'][i]['T'] for c in cohorts})>1:mutable.append(g['group']);W+=g['words']
    return dict(groups=len(ids),mutable_groups=mutable,mutable_group_count=len(mutable),word_opportunities_in_mutable_groups=W,ready=len(mutable)>=10 and W>=1000)

def compare(original,cohorts):
    xs=[F(c['T']) for c in cohorts];value=F(original['T']);low,mid,high=[q(xs,p) for p in (F(1,40),F(1,2),F(39,40))]
    flag='UNDER' if value>high and value-mid>F(1,1000) else 'OVER' if value<low and mid-value>F(1,1000) else 'NOT_FLAGGED'
    return dict(observed=str(value),lower=str(low),median=str(mid),upper=str(high),gap=str(value-mid),observed_per1000=float(value*1000),lower_per1000=float(low*1000),median_per1000=float(mid*1000),upper_per1000=float(high*1000),gap_per1000=float((value-mid)*1000),flag=flag)

def decision(configs):
    flags=[c['flag'] for c in configs.values()]
    return 'LOCAL_COMPOSITION_INTERNAL_ECHO_MISMATCH_'+flags[0] if len(flags)==2 and flags[0]==flags[1] and flags[0] in ('UNDER','OVER') else 'NO_SAME_DIRECTION_INTERNAL_ECHO_MISMATCH'
