from fractions import Fraction as F
CASES=(
    dict(name='binary_positive',rows=((F(3,4),F(1,4)),(F(1,4),F(3,4))),length=6),
    dict(name='ternary_positive',rows=((F(1,2),F(1,3),F(1,6)),(F(1,6),F(1,3),F(1,2))),length=5),
    dict(name='binary_disjoint_support',rows=((F(1),F()),(F(),F(1))),length=6),
    dict(name='ternary_partial_support',rows=((F(1,2),F(1,2),F()),(F(),F(1,2),F(1,2))),length=5))
THRESHOLDS=(F(2),F(4),F(20))
ALPHA=F(1,2)
