"""Source-free rational and dynamic challenges for conditional width planning."""
from fractions import Fraction
from itertools import product
from math import exp, fsum, log
from pathlib import Path
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics.count_extent_planner import width_logs, uniform_logs


def compositions(total, count):
    if count == 1:
        yield (total,)
    else:
        for first in range(1, total-count+2):
            for suffix in compositions(total-first, count-1):
                yield (first,) + suffix


def exact(profile, count, letters):
    numerators = [Fraction(0)] * (letters-count+1)
    for widths in compositions(letters, count):
        value = Fraction(1)
        for w in widths:
            value *= profile[w-1]
        numerators[widths[0]-1] += value
    total = sum(numerators)
    return [float(n/total) for n in numerators]


def sequence_logs(widths, mode):
    count, letters = len(widths), sum(widths)
    result, history = 0., []
    for w in widths:
        if mode == 'UNIFORM':
            values = uniform_logs(count, letters)
        else:
            profile = [log(7 if width % 2 == 0 else 1) for width in range(1, letters+1)]
            if mode == 'ADAPTIVE' and history:
                # Current observed history changes profile shape, not its scale.
                profile = [x + (log(9) if (width + history[-1]) % 3 == 0 else 0.)
                           for width, x in enumerate(profile, 1)]
            if mode == 'ABSENT':
                profile = [log(30 if width == 1 else 1) for width in range(1, letters+1)]
            values = width_logs(profile, count, letters)
        result += float(values[w-1])
        history.append(w)
        count, letters = count-1, letters-w
    return result


def main(output):
    started, maximum, checks, tilts = time.monotonic(), 0., 0, 0
    for letters in range(1, 12):
        for count in range(1, letters+1):
            for pattern in range(4):
                fractions = [Fraction(1+(w*w+pattern*w)%11, 1+(2*w+pattern)%7)
                             for w in range(1, letters+1)]
                logs = [log(float(v)) for v in fractions]
                target = exact(fractions, count, letters)
                a = width_logs(logs, count, letters)
                b = width_logs(logs, count, letters, True)
                maximum = max(maximum, float(np.max(abs(np.exp(a)-target))),
                              float(np.max(abs(np.exp(b)-target))))
                assert np.max(abs(np.exp(a)-target)) < 1e-12
                assert np.max(abs(np.exp(b)-target)) < 1e-12
                for shift, slope in ((0.,0.), (17.,-3.),(-1500.,800.)):
                    transformed = [x+shift+slope*w for w,x in enumerate(logs,1)]
                    c = width_logs(transformed,count,letters)
                    assert np.max(abs(np.exp(c)-np.exp(a))) < 1e-10
                    tilts += 1
                assert np.max(abs(np.exp(uniform_logs(count,letters))-
                                     np.exp(width_logs([0.]*letters,count,letters)))) < 1e-12
                checks += 1
    dynamic = []
    for letters,count in ((7,3),(9,4),(11,4)):
        vectors = list(compositions(letters,count))
        modes = ('UNIFORM','FITTING','ADAPTIVE','ABSENT')
        scores = np.array([[sequence_logs(w,mode) for mode in modes] for w in vectors])
        laws = np.exp(scores)
        assert np.max(abs(laws.sum(axis=0)-1)) < 1e-12
        gains=[]
        for i,mode in enumerate(modes):
            differences=[fsum(laws[:,i]*(scores[:,i]-scores[:,j]))/log(2)
                         for j in range(len(modes)) if j != i]
            assert min(differences)>0
            gains.append({'truth':mode,'KL_bits_to_rivals':differences})
        # The absent world is an actual normalized law with a concentrated width
        # pattern. It need not be accepted merely because one listed rival wins.
        singleton_actual=fsum(laws[i,3]*sum(x==1 for x in w)/count for i,w in enumerate(vectors))
        listed=[fsum(laws[i,j]*sum(x==1 for x in w)/count for i,w in enumerate(vectors)) for j in range(3)]
        assert all(singleton_actual-x > .10 for x in listed)
        dynamic.append({'letters':letters,'count':count,'sequences':len(vectors),'planted':gains,
                        'absent_singleton_fraction':singleton_actual,'listed_singleton_fractions':listed})
    extreme=[]
    for count,letters in ((1,512),(2,512),(17,512),(256,512),(512,512)):
        logs=[-.99*w*w-1600*(w%3==0) for w in range(1,letters+1)]
        a=width_logs(logs,count,letters)
        assert np.all(np.isfinite(a)) if count>1 else a[-1]==0
        assert abs(fsum(map(exp,a))-1)<1e-9
        if count<=17:
            b=width_logs(logs,count,letters,True)
            assert np.array_equal(np.isneginf(a),np.isneginf(b))
            assert np.max(abs(a[np.isfinite(a)]-b[np.isfinite(b)]))<1e-7
        extreme.append({'letters':letters,'count':count,'minimum_finite_log':float(a[np.isfinite(a)].min())})
    packet=dict(status='PASS',source_body_admissions=0,rational_checks=checks,affine_tilt_checks=tilts,
                maximum_probability_error=maximum,dynamic=dynamic,extreme=extreme,
                method='Exact rational enumeration versus vector log convolution and scalar log recursion',
                seconds=time.monotonic()-started)
    p=ROOT/output
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f:json.dump(packet,f,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in packet.items() if k not in ('dynamic','extreme')}))


if __name__=='__main__':
    main(sys.argv[1])
