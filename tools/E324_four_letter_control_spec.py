from fractions import Fraction as F
from itertools import product,permutations
A=tuple('abcd');GLYPHS=tuple('αβγδ');ALPHA=F(1,10);BOUND=2;EPSILON=F(1,5)
SOURCES=({'a':7,'b':2,'c':1,'d':1,'ab':4,'bc':3,'ad':1,'abc':2},{'a':1,'b':2,'c':7,'d':1,'dc':4,'ca':3,'ba':1,'dcb':2})
KEYS=tuple(dict(zip(A,p)) for p in permutations(GLYPHS));PHIS=tuple(dict(zip(A,p)) for p in permutations(A));OBS=tuple(''.join(c) for n in range(3) for c in product(GLYPHS,repeat=n));WORDS=tuple(''.join(c) for n in range(5) for c in product(A,repeat=n))
