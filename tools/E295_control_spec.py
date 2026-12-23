"""Prospective fixed source-free controls. No execution before registration."""
from fractions import Fraction as F
from itertools import product
from tools.E285_control_spec import CASES

SOURCES = (
    {'a':7,'b':2,'ab':4,'ba':1,'aab':3},
    {'a':1,'b':6,'bb':5,'aba':4,'baa':2},
)
ALPHA = F(1,10)
CHANNELS = tuple(dict(**case,bound=2) for case in CASES) + (
    dict(units=('x','xy','xx'),bound=3,
         rules=(('a','x'),('ab','xy'),('aba','xx'),('ba','x')),
         weights=(F(1),F(2),F(3),F(4)),background=F(1,5)),
)
SHORT_OBSERVATIONS = tuple(''.join(c) for n in range(4) for c in product('abxy',repeat=n))
OVERLAP_OBSERVATIONS = ('','a','ab','x','xy','xx')
SCORE_OBSERVATIONS = ('a','aa','x','xx','xy')
COMPARISONS = tuple((si,ci,raw) for si in range(2) for ci in range(5)
                    for raw in (SHORT_OBSERVATIONS if ci<4 else OVERLAP_OBSERVATIONS))
EXPECTED_COMPARISONS = 692
EXPECTED_ORIGINAL_TERMS = 70048
EXPECTED_BOUNDARY_WORDS = 254
SCORE_STEP = 1e-5
SCORE_TOLERANCE = 1e-6
TIME_CAP = 300
AUDIT_CAP = 900
