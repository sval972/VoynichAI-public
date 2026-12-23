"""Count and following-sign forecasts with matched one-outcome marginals."""

from collections import Counter, defaultdict
from fractions import Fraction

from src.statistics import hidden_run_count
from src.statistics import two_hidden_signs as two


ALPHABET = 'abcdefghijklmnopqrstuvwxyz'
LAWS = ('BASE','LATENT','COUPLED')


def observe(word,sign,start,count,role):
    stop = start+count
    left,next_sign,right = word[:start],word[stop],word[stop+1:]
    assert next_sign!=sign and left[-1:]!=sign
    base = role,len(left)+len(right),bool(left),bool(right)
    shape = base,left[-1:] or '<',right[:1] or '>'
    return dict(base=base,shape=shape,shell=left+'*'+right,raw_count=count,
                pair=(str(count) if count<6 else '6+',next_sign))


def fit(rows):
    broad,context,exact = (defaultdict(Counter) for _ in range(3))
    for r in rows:
        broad[r['base']][r['pair']] += 1
        context[r['shape']][r['pair']] += 1
        exact[r['shape'],r['shell']][r['pair']] += 1
    return broad,context,exact


def other(row,tables):
    _,c,x = tables
    key = row['shape'],row['shell']
    total = c.get(row['shape'],Counter())
    own = x.get(key,Counter())
    counts = total-own
    assert counts.total()==total.total()-own.total()
    return counts,key not in x


def local(row,sign,tables):
    raw = tables[0].get(row['base'],Counter())
    a,b = two.margins(raw)
    menu = hidden_run_count.MENU
    signs = tuple(c for c in ALPHABET if c!=sign)
    return tuple({x:Fraction(2*r[x]+1,2*raw.total()+len(xs)) for x in xs}
                 for r,xs in ((a,menu),(b,signs)))


def probabilities(a,b,p,q,audit=False):
    scores = two.probabilities(a,b,p,q,audit)
    return {k:scores[v] for k,v in zip(LAWS,two.LAWS,strict=True)}
