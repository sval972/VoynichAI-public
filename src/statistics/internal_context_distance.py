"""Compare equally sized immediate and distant context for two sign positions."""

from collections import Counter, defaultdict
from fractions import Fraction

from src.statistics.internal_sign_orientation import N


def context_key(row, slot, distant):
    own = row['contexts'][slot]
    picked = row['contexts'][1-slot if distant else slot]
    return (*own[:3],*picked[3:])


def fit(rows):
    tables = {name:defaultdict(Counter) for name in ('NEAR','REMOTE')}
    for row in rows:
        for slot, sign in enumerate(row['letters']):
            for name,distant in (('NEAR',False),('REMOTE',True)):
                tables[name][context_key(row,slot,distant)][sign] += 1
    return tables


def forecast(row, tables, audit=False):
    a,b = row['letters']
    assert a!=b
    result = {}
    for name,distant in (('NEAR',False),('REMOTE',True)):
        x,y = (tables[name].get(context_key(row,k,distant),Counter()) for k in (0,1))
        if audit:
            def p(table, sign):
                return Fraction(2*table[sign]+1,2*table.total()+N)
            original,swapped = p(x,a)*p(y,b),p(x,b)*p(y,a)
        else:
            original,swapped = (2*x[a]+1)*(2*y[b]+1),(2*x[b]+1)*(2*y[a]+1)
        result[name] = Fraction(original,original+swapped)
    return result
