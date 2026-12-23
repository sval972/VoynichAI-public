"""Full two-sign laws with matched one-site marginals for the mixture rivals."""

from collections import Counter, defaultdict
from fractions import Fraction

from src.statistics import hidden_sign_context as single


LAWS = ('LOCAL','LATENT','COUPLED')
WEIGHT = 8


def observe(word,role):
    i,j = 1,len(word)-2
    assert j-i>=3
    masked = word[:i]+'*'+word[i+1:j]+'*'+word[j+1:]
    singles = tuple(dict(shape=(role,len(word),slot),previous=masked[k-1],following=masked[k+1],masked=masked)
                    for slot,k in enumerate((i,j)))
    return dict(masked=masked,shape=(role,len(word),word[0],word[-1]),singles=singles,true=(word[i],word[j]))


def fit(rows):
    one = single.fit(t | dict(true=x) for r in rows for t,x in zip(r['singles'],r['true'],strict=True))
    broad,exact = defaultdict(Counter),defaultdict(Counter)
    for row in rows:
        broad[row['shape']][row['true']] += 1
        exact[row['shape'],row['masked']][row['true']] += 1
    return one,broad,exact


def other_counts(row,fitted):
    _,broad,exact = fitted
    key = row['shape'],row['masked']
    b = broad.get(row['shape'],Counter())
    t = exact.get(key,Counter())
    q = b-t
    assert q.total()==b.total()-t.total()
    return q,key not in exact


def margins(q):
    left,right = Counter(),Counter()
    for (a,b),n in q.items():
        left[a] += n
        right[b] += n
    return left,right


def movable(q):
    n = q.total()
    a,b = margins(q)
    return any(n*q[x,y]!=k*l for x,k in a.items() for y,l in b.items())


def local(row,fitted,audit=False):
    return tuple(single.forecast(r,fitted[0],audit)['JOINT'] for r in row['singles'])


def probabilities(a,b,p,q,audit=False):
    left,right = p
    original = left[a]*right[b]
    n = q.total()
    if not n:
        return dict.fromkeys(LAWS,original)
    if audit:
        m1 = sum(c for (x,_),c in q.items() if x==a)
        m2 = sum(c for (_,y),c in q.items() if y==b)
        rate = Fraction(n,n+WEIGHT)
        latent = (1-rate)*original + rate*Fraction(m1*m2,n*n)
        coupled = (1-rate)*original + rate*Fraction(q[a,b],n)
    else:
        m1,m2 = margins(q)
        latent = (WEIGHT*original+Fraction(m1[a]*m2[b],n))/(n+WEIGHT)
        coupled = (WEIGHT*original+q[a,b])/(n+WEIGHT)
    return dict(LOCAL=original,LATENT=latent,COUPLED=coupled)
