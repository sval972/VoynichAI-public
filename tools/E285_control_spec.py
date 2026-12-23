from fractions import Fraction as F
from itertools import product
CASES=(dict(units=('x','xy'),rules=(('aa','x'),('a','xy')),background=F(1,1000),weights=(F(2),F(1,2))),dict(units=('a','aa'),rules=(('a','a'),('ba','aa')),background=F(1,1000),weights=(F(1,3),F(4))),dict(units=('x','xx'),rules=(('a','x'),('aa','x'),('ab','xx')),background=F(1,5),weights=(F(1,4),F(2),F(3))),dict(units=('x','xy'),rules=(),background=F(1,1000),weights=()))
WORDS=sorted(''.join(x) for n in range(5) for x in product('ab',repeat=n))
PRIOR=tuple((w,F(i+1,496)) for i,w in enumerate(WORDS))
FIT_PRIOR=(('a',F(1,4)),('b',F(1,4)),('aa',F(1,8)),('ab',F(1,8)),('ba',F(1,8)),('bb',F(1,8)))
