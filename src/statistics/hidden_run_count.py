"""Normalized count laws from a masked maximal literal run."""

from collections import Counter, defaultdict
from fractions import Fraction


MENU = ('1','2','3','4','5','6+')


def observation(word,sign,start,count,role):
    left,right = word[:start],word[start+count:]
    assert word[start:start+count]==sign*count and left[-1:]!=sign and right[:1]!=sign
    place = 'ONLY' if not left and not right else 'START' if not left else 'END' if not right else 'BODY'
    return dict(sign=sign,shape=(role,place,len(left)+len(right)),flanks=(left[-1:] or '<',right[:1] or '>'),
                shell=left+'*'+right,raw_count=count,outcome=str(count) if count<6 else '6+')


def fit(rows):
    tables = [defaultdict(Counter) for _ in range(3)]
    for r in rows:
        a = r['shape']
        keys = a,(a,r['flanks']),(a,r['shell'])
        for table,key in zip(tables,keys,strict=True):
            table[key][r['outcome']] += 1
    return tables


def smooth(table,key,prior,n,audit):
    counts = table.get(key,Counter())
    total = counts.total()
    if audit and total:
        weight = Fraction(total,total+n)
        return {x:weight*Fraction(counts[x],total)+(1-weight)*p for x,p in prior.items()}
    return {x:(counts[x]+n*p)/(total+n) for x,p in prior.items()}


def probabilities(row,tables,audit=False):
    a = row['shape']
    base = smooth(tables[0],a,dict.fromkeys(MENU,Fraction(1,len(MENU))),4,audit)
    near = smooth(tables[1],(a,row['flanks']),base,8,audit)
    whole = smooth(tables[2],(a,row['shell']),near,8,audit)
    return dict(ROLE=base,FLANK=near,SHELL=whole)
