"""Frozen correspondence and address rules. No native data are embedded."""
from pathlib import Path
import sqlite3

def connection():
    return sqlite3.connect(Path('data/processed/corpus.sqlite3').resolve().as_uri()+'?mode=ro',uri=True)

SPANS = {**{q:(8*q-7,8*q) for q in range(1,8)},8:(57,66),9:(67,68),10:(69,70),
         11:(71,72),12:(73,74),13:(75,84),14:(85,86),15:(87,90),16:(91,92),
         17:(93,96),18:(97,98),19:(99,102),20:(103,116)}


CROSS = dict(zip('o9a8eys4iNnImMc12gfhkJFHK',
                 ('o','y','a','d','l','r','s','q','i','n','in','ii','iin','iiin','e','ch','sh',
                  'p','f','k','t','cph','cfh','ckh','cth'), strict=True))
CROSS.update({'p':'m', 'z':'ir', 'Z':'iir', 'C':'ee', 'd':'eee'})

def locate(raw, idx, n, left, right):
    words=raw.split('.')
    if len(words)!=n:
        return 'word_count'
    words[idx]=None   # Erase before any mapping, hashing or identity comparison.
    def edge(i):
        if i<0:return '^'
        if i>=n:return '$'
        if words[i] is None:return None
        if not words[i] or any(c not in CROSS for c in words[i]):return None
        return ''.join(CROSS[c] for c in words[i])
    if (edge(idx-1),edge(idx+1))!=(left,right):
        return 'unconfirmed_flanks'
    # An unknown neighbour at another position can duplicate the flank pair.
    for j in range(n):
        if j!=idx and edge(j-1) in (None,left) and edge(j+1) in (None,right):
            return 'nonunique_flanks'
    return 'addressed'

