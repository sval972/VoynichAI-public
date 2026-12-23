from fractions import Fraction as F
from math import lcm
from random import Random
from tools.E324_four_letter_control_spec import A,GLYPHS,ALPHA,BOUND,SOURCES,KEYS,PHIS,OBS,WORDS
SOURCE_OUTSIDE={'a':1,'b':1,'c':1,'d':1,'aa':24,'bb':12,'cc':8,'dd':4,'aaaa':8,'bbbb':4}
OUTSIDE=(dict(kind='source_outside',word_counts=SOURCE_OUTSIDE,epsilon=F(1,5),seeds=(8101,8102)),
         dict(kind='channel_outside',word_counts=SOURCES[0],epsilon=F(4,5),seeds=(9101,9102)))
IN_SEEDS=(7101,7102)
N=512
SIZES=(1,8,64,192,512)
THRESHOLD=F(20)
CONFIDENCE_DIAGNOSTIC=F(19,20)

def sample(row,seed):
    den=lcm(*(p.denominator for p in row));weights=[p.numerator*(den//p.denominator) for p in row]
    assert sum(weights)==den;rng=Random(seed);result=[]
    for _ in range(N):
        k=rng.randrange(den)
        for i,w in enumerate(weights):
            if k<w:result.append(OBS[i]);break
            k-=w
    return result
