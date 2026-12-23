from fractions import Fraction as F
from itertools import product
INTERIOR=('COPY','DELETE','SUBSTITUTE','INSERT','STOP')
END=('INSERT','STOP')
ALPHABET='ab'
def words(n):return tuple(''.join(v) for k in range(n+1) for v in product(ALPHABET,repeat=k))
PROFILES={
 'UNIFORM':{'INTERIOR':dict(zip(INTERIOR,[F(1,5)]*5)),'END':dict(zip(END,[F(1,2)]*2)),'INSERT':{'a':F(1,2),'b':F(1,2)},'SUBSTITUTE':{'a':F(1,2),'b':F(1,2)}},
 'ASYMMETRIC':{'INTERIOR':dict(zip(INTERIOR,map(F,('1/10','1/5','3/10','3/20','1/4')))),'END':{'INSERT':F(2,5),'STOP':F(3,5)},'INSERT':{'a':F(2,3),'b':F(1,3)},'SUBSTITUTE':{'a':F(1,4),'b':F(3,4)}},
 'COPY_HEAVY':{'INTERIOR':dict(zip(INTERIOR,map(F,('7/10','1/20','1/20','3/20','1/20')))),'END':{'INSERT':F(1,5),'STOP':F(4,5)},'INSERT':{'a':F(3,5),'b':F(2,5)},'SUBSTITUTE':{'a':F(4,5),'b':F(1,5)}}}
DATASETS={
 'EMPTY':(('', ''),),
 'EARLY_STOP':(('ab','a'),('ab',''),('aa','a')),
 'INSERTIONS':(('', 'ab'),('', 'aa'),('a','b')),
 'REPETITION':(('aa','aa'),('aa','a'),('a','aa'),('aa','aa')),
 'UNSEEN_B':(('a','a'),('aa','a'),('a','')),
 'MIXED':(('ab','ba'),('b','ab'),('','b'),('ba',''))}
MODES={'EDIT_ONLY':F(1),'FIXED_MIXTURE':F(1,4)}
DERIVATIVE_CASES=tuple((profile,previous,target,row) for profile in PROFILES for previous,target in (('ab','a'),('a','ab'),('','ba')) for row in ('INTERIOR','END','INSERT','SUBSTITUTE'))
def background(previous,target):
 if not target:return F(1,2)
 first=({'a':F(2,5),'b':F(1,10)} if previous.endswith('a') else {'a':F(1,10),'b':F(2,5)} if previous.endswith('b') else {'a':F(3,10),'b':F(1,5)})
 p=first[target[0]]
 for c in target[1:]:p*=F(3,10) if c=='a' else F(1,5)
 return p*F(1,2)
