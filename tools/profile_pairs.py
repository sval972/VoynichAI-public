"""Anonymous catalogue pair denominators. Only aggregate counts enter."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations_with_replacement
from math import comb
from pathlib import Path
import sys
import json

sys.path.insert(0, str(Path(__file__).resolve().parent))
import profile_coverage as pc

SCOPES = (*pc.SCOPES, 'cross')
FIELDS = ('H','L','I','profile')


def read():
    raw=pc.pinned()
    pc.audit(raw)
    return {s:pc.contributions(pc.project(json.loads(raw[s])))['sheet']
            for s in pc.SCOPES}


def group(k):
    return k.partition('-')[0]


def delta(a,b):
    return ''.join(c for k,c in enumerate('HLI') if a[k]!=b[k]) or '='


def pattern(c,d=None):
    if d is None:
        return CounterSum((delta(p,q), n*c[q] if p!=q else comb(n,2))
                          for p,q in combinations_with_replacement(c,2) for n in [c[p]])
    return CounterSum((delta(p,q),n*m) for p,n in c.items() for q,m in d.items())


def CounterSum(items):
    r=Counter()
    for key,n in items:
        if n:
            r[key]+=n
    return r


def splitparts(bank,keys,scope):
    labs=('train','validation') if scope=='cross' else (scope,)
    return [sum((bank[x].get(k,Counter()) for k in keys),Counter()) for x in labs]


def pack(sizes,between):
    total=sum(sum(s) for s in sizes)
    if not total:
        return 0
    if len(sizes[0])==1:
        cap=total//2
    else:
        cap=min(map(sum,zip(*sizes)))
    return min(cap,total-max(map(sum,sizes))) if between else cap


def entries(bank,scope,between):
    groups=defaultdict(list)
    for s in bank['all']:
        groups[group(s) if between else s].append(s)
    for unit,keys in groups.items():
        cells=splitparts(bank,keys,scope)
        if not sum(map(bool,cells)):
            continue
        result=pattern(*cells)
        sizes=[]
        for k in keys:
            one=splitparts(bank,[k],scope)
            sizes.append(tuple(c.total() for c in one))
            if between:
                result.subtract(pattern(*one))
        pc.require(all(n>=0 for n in result.values()),'negative pairs')
        counts=+result
        n=sum(map(sum,sizes))
        if scope=='cross':
            participants=sum(sum(row[i] for i in (0,1)
                             if cells[1-i].total()>(row[1-i] if between else 0)) for row in sizes)
        else:
            participants=n if counts else 0
        capacity=pack(sizes,between)
        pc.require(bool(counts)==bool(capacity)==bool(participants),'no opportunity')
        yield unit,n,participants,counts,capacity


def differing(patterns,field):
    return sum(n for k,n in patterns.items() if k!='=' and (field=='profile' or field in k))


def pairs(bank,scope,between):
    e=list(entries(bank,scope,between))
    usable=[row for row in e if row[3]]
    counts=sum((row[3] for row in e), Counter())
    panels=sum(row[1] for row in e)
    result=dict(units=len(e),usable=len(usable),panels=panels,partners=sum(row[2] for row in e),
                patterns=dict(counts),pairs=counts.total(),disjoint=sum(row[4] for row in e),
                represented_gatherings=len({(u if between else group(u)) for u,*_ in usable}))
    for name in FIELDS:
        nums=[differing(row[3],name) for row in usable]
        mixed=[row for row,y in zip(usable,nums) if y]
        rate=sum((F(y,row[3].total()) for row,y in zip(usable,nums)),F())
        result[name]=dict(pairs=sum(nums), mixed_units=len(mixed),
                          mixed_panels=sum(row[1] for row in mixed),
                          mixed_participants=sum(row[2] for row in mixed),
                          equal_unit=str(rate/len(usable)) if usable else None)
    return result


def source(bank,scope):
    within=defaultdict(set)
    for s,_,_,c,_ in entries(bank,scope,False):
        for f in FIELDS:
            if differing(c,f):
                within[f].add(group(s))
    between={g:c for g,_,_,c,_ in entries(bank,scope,True)}
    out={}
    for f in FIELDS:
        b={g for g,c in between.items() if differing(c,f)}
        w=within[f]
        out[f]=[len(w-b),len(b-w),len(w&b)]
    return out


def inventory(bank):
    out={}
    for key,between in [('within',False),('between',True)]:
        stats={s:pairs(bank,s,between) for s in SCOPES}
        pc.require(Counter(stats['all']['patterns'])==
                   sum((Counter(stats[k]['patterns']) for k in SCOPES[1:]),Counter()),'pair sum')
        out[key]=stats
    out['sources']={s:source(bank,s) for s in SCOPES}
    return out


if __name__=='__main__':
    print(json.dumps(inventory(read()),indent=2,sort_keys=True))
