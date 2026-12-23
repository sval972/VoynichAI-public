"""Predict a complete ordered width vector using a matched donor slot."""

from collections import Counter, defaultdict
from fractions import Fraction
from math import comb


def shape(word,widths):
    return len(word),len(widths),word.startswith('q'),word.endswith('y')


def fit(rows):
    target,common,condition = (defaultdict(Counter) for _ in range(3))
    for r in rows:
        key = r['target_key'],r['donor_shape']
        y = r['width']
        target[r['target_key']][y] += 1
        common[key][y] += 1
        for d in (r['near'],r['remote']):
            condition[key,d][y] += 1
    return target,common,condition


def smooth(counts,y,prior,n,audit=False):
    t = counts.total()
    if audit and t:
        return Fraction(t,t+n)*Fraction(counts[y],t)+Fraction(n,t+n)*prior
    return (counts[y]+n*prior)/(t+n)


def probabilities(row,tables,audit=False):
    t,c,d = tables
    y = row['width']
    key = row['target_key'],row['donor_shape']
    length,parts,*_ = row['target_key'][1]
    assert len(y)==parts and sum(y)==length and min(y)>0
    menu = comb(length-1,parts-1)
    p = smooth(t.get(key[0],Counter()),y,Fraction(1,menu),4,audit)
    base = smooth(c.get(key,Counter()),y,p,8,audit)
    near = smooth(d.get((key,row['near']),Counter()),y,base,8,audit)
    remote = smooth(d.get((key,row['remote']),Counter()),y,base,8,audit)
    return dict(BASE=base,NEAR=near,REMOTE=remote)
