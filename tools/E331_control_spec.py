from fractions import Fraction as F
from tools.E324_four_letter_control_spec import A,GLYPHS,ALPHA,BOUND,SOURCES,KEYS,OBS,WORDS
from tools.E326_control_spec import CASES,THRESHOLDS
EPSILONS=tuple(F(i,10) for i in range(1,10))
WEIGHTS=(F(),F(1,2),F(1))
MULTIPLICITY=24
def alternative_rows(width):
 return ((F(9,10),F(1,10)),(F(1,10),F(9,10))) if width==2 else ((F(1,5),F(1,5),F(3,5)),(F(3,5),F(1,5),F(1,5)))
