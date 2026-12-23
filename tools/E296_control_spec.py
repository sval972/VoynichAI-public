from fractions import Fraction as F
ALPHABET_SIZES=(2,8,24,48)
BOUNDS=(2,8)
UNITS=('§','§§')
BACKGROUND=F(1,1000)
CASE_SECONDS=20
WORKER_SECONDS=900
ACTION_CAP=10000
GROWTH_CAP=100000

def specification(size,bound,inventory):
 alphabet=tuple(chr(97+i) for i in range(size))
 allrules=[(''.join(alphabet[(i+j)%size] for j in range(n)),UNITS[(n*size+i)%2]) for n in range(1,bound+1) for i in range(size)]
 rules=tuple(allrules[:min(64,size*bound)]) if inventory=='RULES' else ()
 return dict(alphabet=alphabet,units=UNITS,bound=bound,rules=rules,weights=(F(1),)*len(rules),background=BACKGROUND)

CASES=tuple((a,b,inventory,raw,False) for a in ALPHABET_SIZES for b in BOUNDS for inventory in ('NONE','RULES') for raw in UNITS)+tuple((2,2,inventory,raw,True) for inventory in ('NONE','RULES') for raw in UNITS)
assert len(CASES)==36

class ConstantSource:
 order=2
 def __init__(self,alphabet):self.alphabet=tuple(alphabet)
 def next_probability(self,context,char):return F(1,2) if char is None else F(1,2*len(self.alphabet))
