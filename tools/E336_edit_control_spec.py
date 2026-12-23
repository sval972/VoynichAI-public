from fractions import Fraction as F
from itertools import product
ALPHABET='ab';ACTION_ALPHA=F(1,2);EMISSION_ALPHA=F(1,10);STRENGTH=F(20);MIX_WEIGHT=F(1,4)
CASES=(dict(name='MIXED',pairs=(('',''),('a','a'),('ab','ba'),('ba','b'),('aa','aba'),('b','abb'))),dict(name='COPY_ONLY',pairs=(('a','a'),('b','b'),('ab','ab'),('ba','ba'))),dict(name='INSERT_EMPTY',pairs=(('','ab'),('','b'),('',''))))
PREVIOUS=tuple(''.join(c) for n in range(4) for c in product(ALPHABET,repeat=n))
WORDS=tuple(''.join(c) for n in range(5) for c in product(ALPHABET,repeat=n))
