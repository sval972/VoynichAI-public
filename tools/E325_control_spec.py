from fractions import Fraction as F
from math import lcm
from random import Random
from tools.run_positional_inventory import readgz
from tools.E324_four_letter_control_spec import OBS
SEEDS=(6011,6012)
SIZES=(1,8,64,192)
TRAIN=192
HELDOUT=64

def profiles():
    return tuple(tuple(F(*p) for p in r['conditional']) for r in readgz('results/E324/v1/candidate_profiles.jsonl.gz'))

def draw(row,seed):
    D=lcm(*(p.denominator for p in row))
    weights=tuple(p.numerator*(D//p.denominator) for p in row)
    assert sum(weights)==D
    rng=Random(seed);result=[]
    for _ in range(TRAIN+HELDOUT):
        k=rng.randrange(D)
        for i,w in enumerate(weights):
            if k<w:
                result.append(OBS[i]);break
            k-=w
    return result
