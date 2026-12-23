"""E1109 q-decoration law using E037's preserved exact fixed-margin math."""
from collections import Counter,defaultdict
from fractions import Fraction
from math import log2
from src.statistics.conditional_layout import distribution,total

CELLS=('interior_r','interior_m','last_r','last_m')
# Reused E037 labels are mathematical table coordinates only:
# interior/last = previous not-y/y, r/m = target non-q/q.

def collect(lines,representation):
    q,y=('q','y') if representation=='EVA' else ('D1','A2')
    if representation not in ('EVA','STA'):
        raise ValueError(representation)
    strata=defaultdict(Counter)
    groups={};ledger=[]
    for source_index,r in lines:
        if r['split']!='train':
            raise ValueError('Non-TRAIN row')
        words=[tuple(w) for w in (r['tokens'] if representation=='EVA' else r['units'])]
        if len(words)<3 or any(not w for w in words):
            raise ValueError('Invalid eligible line')
        for i in range(1,len(words)):
            word=words[i];prefixed=word[0]==q
            base=word[1:] if prefixed else word
            role='SECOND' if i==1 else ('LAST' if i==len(words)-1 else 'INTERIOR')
            event=dict(source_index=source_index,locus=r['locus_id'],index=i,page=r['page'],group=r['folio_group'],
                base=base,role=role,q=prefixed,y=words[i-1][-1]==y,excluded=not base)
            ledger.append(event)
            if not base:
                continue
            assert base[-1]==word[-1]
            context=r['page'],base,role
            if context in groups and groups[context]!=r['folio_group']:
                raise ValueError('Group inconsistency')
            groups[context]=r['folio_group']
            cell=('last_' if event['y'] else 'interior_')+('m' if prefixed else 'r')
            strata[context][cell]+=1
    result=[]
    for context,counts in sorted(strata.items()):
        complete={k:counts[k] for k in CELLS}
        lo,weights,den,mean=distribution(complete)
        result.append(dict(context=context,group=groups[context],counts=complete,n=sum(complete.values()),
                           variable=len(weights)>1))
    return result,ledger

def rational(value):
    value=Fraction(value)
    return dict(exact=str(value),decimal=float(value))

def measure(strata):
    old=total(strata)
    likelihood=Fraction(1)
    for s in strata:
        lo,weights,den,mean=distribution(s['counts'])
        if len(weights)==1:
            continue
        tilted=sum(w*2**(lo+i) for i,w in enumerate(weights))
        likelihood*=Fraction(2**s['counts']['last_m']*den,tilted)
    offset=old['distribution']['offset']
    weights=[int(w) for w in old['distribution']['weights']]
    denominator=int(old['distribution']['denominator'])
    observed=old['observed_last_m']
    lower=Fraction(sum(w for i,w in enumerate(weights) if offset+i<=observed),denominator)
    expected=Fraction(int(old['expected_last_m']['numerator']),int(old['expected_last_m']['denominator']))
    return dict(observed=observed,expected=rational(expected),excess=rational(observed-expected),
                upper_tail=rational(Fraction(int(old['upper_tail']['numerator']),int(old['upper_tail']['denominator']))),
                lower_tail=rational(lower),likelihood_ratio_or2=rational(likelihood),
                log2_likelihood_ratio_or2=log2(likelihood.numerator)-log2(likelihood.denominator),
                distribution=old['distribution'])

def support(strata):
    variable=[s for s in strata if s['variable']]
    totals=Counter()
    for s in variable:
        totals[s['group']]+=s['n']
    return dict(total_strata=len(strata),total_occurrences=sum(s['n'] for s in strata),
                variable_strata=len(variable),variable_occurrences=sum(s['n'] for s in variable),
                variable_groups=len(totals),variable_group_counts=dict(sorted(totals.items())),
                ready=sum(s['n'] for s in variable)>=50 and len(variable)>=10 and len(totals)>=5)

def holm(tails):
    ordered=sorted(enumerate(tails),key=lambda pair:pair[1])
    result=[None]*len(tails);running=Fraction(0)
    for rank,(index,p) in enumerate(ordered):
        running=max(running,min(Fraction(1),(len(tails)-rank)*p))
        result[index]=running
    return result
