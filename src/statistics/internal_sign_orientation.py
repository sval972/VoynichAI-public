"""Matched two-site orientation forecasts on fully specified word templates."""

from collections import Counter, defaultdict
from fractions import Fraction
from string import ascii_lowercase


ALPHABET = ascii_lowercase
N = len(ALPHABET)
SHRINK = 8
LAWS = ('INDEPENDENT','SHARED','TEMPLATE')


def observe(word, role):
    i,j = 1,len(word)-2
    assert j-i>=2 and set(word)<=set(ALPHABET)
    template = word[:i]+'*'+word[i+1:j]+'*'+word[j+1:]
    swapped = word[:i]+word[j]+word[i+1:j]+word[i]+word[j+1:]
    contexts = tuple((role,len(word),k,word[p-1],word[p+1]) for k,p in enumerate((i,j)))
    return dict(template=(role,template),contexts=contexts,letters=(word[i],word[j]),swapped=swapped,
                coarse=(role,len(word)),fine=(role,len(word),word[0],word[-1]))


def fit(rows):
    tables = {key:defaultdict(lambda:[Counter(),Counter(),Counter()]) for key in ('template','coarse','fine')}
    contexts = defaultdict(Counter)
    for row in rows:
        a,b = row['letters']
        for key,table in tables.items():
            joint,left,right = table[row[key]]
            joint[a,b] += 1
            left[a] += 1
            right[b] += 1
        for key,sign in zip(row['contexts'],(a,b),strict=True):
            contexts[key][sign] += 1
    return tables,contexts


def cell(table, key, a,b):
    joint,left,right = table.get(key,(Counter(),Counter(),Counter()))
    return joint[a,b],left[a],right[b],left.total()


def shared_distribution(row, tables, a,b):
    exact = cell(tables['template'],row['template'],a,b)
    broad = [n-m for n,m in zip(cell(tables['coarse'],row['coarse'],a,b),exact,strict=True)]
    fine = [n-m for n,m in zip(cell(tables['fine'],row['fine'],a,b),exact,strict=True)]
    assert min(broad+fine)>=0
    q = tuple(Fraction(2*n+p,2*broad[3]+N*N) for n,p in zip(broad[:3],(1,N,N),strict=True))
    shared = tuple((x+SHRINK*y)/(fine[3]+SHRINK) for x,y in zip(fine[:3],q,strict=True))
    local = tuple((x+SHRINK*y)/(exact[3]+SHRINK) for x,y in zip(exact[:3],shared,strict=True))
    return shared,local


def weights(row, fitted, a,b):
    tables, contexts = fitted
    _,left,right = tables['template'].get(row['template'],(Counter(),Counter(),Counter()))
    marginals = []
    for key,sign,exact in zip(row['contexts'],(a,b),(left,right),strict=True):
        broad = contexts.get(key,Counter())
        n = broad.total()-exact.total()
        count = broad[sign]-exact[sign]
        assert 0<=count<=n
        prior = Fraction(2*count+1,2*n+N)
        marginals.append((exact[sign]+SHRINK*prior)/(exact.total()+SHRINK))
    base = marginals[0]*marginals[1]
    shared,local = shared_distribution(row,tables,a,b)
    return (base, *(base*joint/(x*y) for joint,x,y in (shared,local)))


def forecast(row, fitted, audit=False):
    a,b = row['letters']
    assert a!=b
    left = weights(row,fitted,a,b)
    right = weights(row,fitted,b,a)
    return {law:(1/(1+y/x) if audit else x/(x+y))
            for law,x,y in zip(LAWS,left,right,strict=True)}
