"""Fixed documented-unit pair relation and occurrence counts; no source I/O."""
from collections import Counter,defaultdict
from itertools import combinations
from src.statistics.unit_edit_support import erasure_contexts,unit_heads,one_unit_pair

def count(text,units,audit=False):
    words=text.split(' ');assert words and all(w and set(w)<=set('abcdefghijklmnopqrstuvwxyz') for w in words)
    assert units and all(u and len(u)<=5 and set(u)<=set('abcdefghijklmnopqrstuvwxyz') for u in units)
    assert set('abcdefghijklmnopqrstuvwxyz')<=set(units)
    total=len(words)*(len(words)-1)//2
    if audit:
        typed=broad=0
        for x,y in combinations(words,2):
            if x==y:continue
            typed+=int(len(x)==len(y) and sum(a!=b for a,b in zip(x,y))==1)
            if abs(len(x)-len(y))<=5:broad+=int(one_unit_pair(x,y,units))
    else:
        frequency=Counter(words);types=sorted(frequency);heads=unit_heads(units);buckets=defaultdict(list);edges=set()
        for word in types:
            for key in set(erasure_contexts(word,heads)):buckets[key].append(word)
        for bucket in buckets.values():
            for x,y in combinations(bucket,2):edges.add((min(x,y),max(x,y)))
        broad=sum(frequency[x]*frequency[y] for x,y in edges)
        typed=sum(frequency[x]*frequency[y] for x,y in combinations(types,2) if len(x)==len(y) and sum(a!=b for a,b in zip(x,y))==1)
    assert 0<=typed<=broad<=total
    return [total,typed,broad]

def records_count(records,texts,units,audit=False,budget=lambda:None):
    assert len(records)==len(texts);out=[0,0,0]
    for r,text in zip(records,texts):
        assert list(map(len,r['text'].split(' ')))==list(map(len,text.split(' ')))
        assert sum(map(len,text.split(' ')))+len(text.split(' '))-1<=512
        counted=count(text,units,audit)
        out=[x+y for x,y in zip(out,counted)];budget()
    return out

def assess(book,audit=False):
    from tools.E2211 import estimate
    models=('POOL_BASE','PROFILE_FRESH','POST_EVENT_IDENTITY')
    support=dict(groups=len(book),records=sum(r['records'] for r in book.values()),observed_palette_pairs=sum(r['observed'][2] for r in book.values()),pair_opportunity_groups=sum(r['observed'][0]>0 for r in book.values()))
    support['passes']=support['groups']>=20 and support['records']>=200 and support['observed_palette_pairs']>=50 and support['pair_opportunity_groups']>=20
    tests={}
    for mi,m in enumerate(models):
        assert all(len(r['generation'][m])==19 and all(d[0]==r['observed'][0] for d in r['generation'][m]) for r in book.values())
        values={g:(r['observed'][2]-sum(d[2] for d in r['generation'][m])/19)/r['observed'][0] if r['observed'][0] else 0. for g,r in book.items()}
        tests[m]=estimate(values,(2242200,2242300,2242100)[mi],.005,audit) if support['passes'] else dict(status='UNASSESSABLE')
    p=tests['POST_EVENT_IDENTITY'];return dict(support=support,tests=tests,stronger_primary_lower_beyond_margin=bool(support['passes'] and p['range'][0]>.005+1e-9))

def verdict(cells):
    if len(cells)!=4 or not all(x['support']['passes'] for x in cells.values()):return 'UNASSESSABLE_PALETTE_RELATIVE_SUPPORT'
    statuses=[x['tests']['POST_EVENT_IDENTITY']['status'] for x in cells.values()]
    for status,result in [('POSITIVE','PALETTE_RELATIVE_SHORTFALL'),('NEGATIVE','PALETTE_RELATIVE_OVERPREDICTION'),('EQUIVALENT','PALETTE_RELATIVE_WITHIN_BAND')]:
        if all(x==status for x in statuses):return result
    return 'OPEN_OR_MIXED_PALETTE_RELATIVE_RESULT'
