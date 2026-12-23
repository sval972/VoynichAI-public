"""Fixed-prediction novelty classification and conserved endpoint-gain summaries."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import fsum,log2
import random
CLASSES=('KNOWN_SURFACE','NEW_UNSUPPORTED','NEW_SURFACE_KNOWN_BASE','NEW_BASE')

def vocabularies(snapshot):
    return tuple(frozenset(tuple(w) for role in snapshot[name]['words'] for w,n in role['entries'] if n>0) for name in ('raw','base'))

def canonical(word,q):
    word=tuple(word)
    if not word:raise ValueError('Empty target word')
    if word[0]!=q:return word
    if len(word)>1 and word[1]!=q:return word[1:]
    return None

def classify(word,q,raw,base):
    word=tuple(word);b=canonical(word,q)
    if word in raw:return 'KNOWN_SURFACE',b
    if b is None:return 'NEW_UNSUPPORTED',None
    return ('NEW_SURFACE_KNOWN_BASE' if b in base else 'NEW_BASE'),b

def support(rows):
    selected=[r for r in rows if r['novelty']=='NEW_BASE']
    groups=Counter(r['group'] for r in selected)
    return dict(n=len(rows),new_base_occurrences=len(selected),new_base_groups=len(groups),
        group_new_base_counts=dict(sorted(groups.items())),ready=len(selected)>=100 and len(groups)>=10)

def endpoint_gain(row):
    ratio=F(row['p']['RAW_QY'])/F(row['p']['RAW'])
    if ratio<=0:raise ValueError('Nonpositive fixed probability')
    return log2(ratio.numerator)-log2(ratio.denominator)

def summarize(rows,y,q):
    allgroups=sorted({r['group'] for r in rows});counts=Counter(r['group'] for r in rows)
    totals={g:fsum(endpoint_gain(r) for r in rows if r['group']==g) for g in allgroups}
    result=[]
    for category in CLASSES:
        selected=[r for r in rows if r['novelty']==category];groups=[]
        for group in allgroups:
            chosen=[r for r in selected if r['group']==group]
            total=fsum(endpoint_gain(r) for r in chosen)
            groups.append(dict(group=group,n=len(chosen),gain=total/len(chosen) if chosen else None,
                all_target_contribution=total/counts[group]))
        present=[g for g in groups if g['n']]
        cells=Counter((r['previous_end']==y,r['word'][0]==q) for r in selected)
        summary=dict(n=len(selected),supported_groups=len(present),groups=groups,
            absent_groups=[g['group'] for g in groups if not g['n']],
            word_types=len({tuple(r['word']) for r in selected}),
            canonical_base_types=len({tuple(r['canonical_base']) for r in selected if r['canonical_base'] is not None}),
            cells=[dict(previous_y=a,target_q=b,n=cells[a,b]) for a,b in ((False,False),(False,True),(True,False),(True,True))],
            equal_group_contribution=fsum(g['all_target_contribution'] for g in groups)/len(allgroups),
            token_contribution=fsum(endpoint_gain(r) for r in selected)/len(rows),gain=None)
        if present:
            rng=random.Random(1116);draws=[]
            for _ in range(2000):draws.append(fsum(present[rng.randrange(len(present))]['gain'] for _ in present)/len(present))
            draws.sort()
            def quantile(p):
                value=p*1999;i=int(value);return draws[i]+(value-i)*(draws[i+1]-draws[i])
            summary['gain']=dict(equal_group=fsum(g['gain'] for g in present)/len(present),
                pooled=fsum(endpoint_gain(r) for r in selected)/len(selected),low=quantile(.025),high=quantile(.975))
        result.append(dict(category=category,**summary))
    allscore=dict(n=len(rows),groups=[dict(group=g,n=counts[g],gain=totals[g]/counts[g]) for g in allgroups],
        equal_group=fsum(totals[g]/counts[g] for g in allgroups)/len(allgroups),pooled=fsum(endpoint_gain(r) for r in rows)/len(rows))
    assert abs(fsum(r['equal_group_contribution'] for r in result)-allscore['equal_group'])<1e-12
    assert abs(fsum(r['token_contribution'] for r in result)-allscore['pooled'])<1e-12
    newbase=next(r for r in result if r['category']=='NEW_BASE')
    primary=newbase['gain'] is not None and newbase['gain']['equal_group']>.01 and newbase['gain']['low']>0
    return dict(classes=result,all_targets=allscore,primary=primary)
