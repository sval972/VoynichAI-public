"""Finite synthetic controls conditional on the released, separate margin sizes."""
from collections import Counter
from fractions import Fraction
from itertools import permutations
from pathlib import Path
import json
from tools.rybak_fresh_wheel_exchange import synthetic_check


def distribution(cells, odds):
    """Grant one independently learned rare/rare preference in each eligible cell."""
    dist = Counter({0: Fraction(1)})
    for cell in cells:
        left, right = cell['left'], cell['right']
        assert left[0] == right[0] == 1
        tails = [i for i,n in enumerate(right) for _ in range(n)]
        # Positions with the same prefix are still distinct. The first
        # position is the sole instance of the invented rare prefix.
        assignments = set(permutations(tails))
        freq = Counter(int(a[0] == 0) for a in assignments)
        scaled = {hit:n*odds**hit for hit,n in freq.items()}
        norm = sum(scaled.values())
        local = {k:Fraction(v,norm) for k,v in scaled.items()}
        assert local[1] == Fraction(odds,odds+len(tails)-1)
        merged = Counter()
        for a,p in dist.items():
            for b,q in local.items(): merged[a+b] += p*q
        dist = merged
    assert sum(dist.values()) == 1
    return dist


def main():
    base=Path('results/preparation')
    data=json.loads((base/'wheel_window_tail_census.json').read_text())['tail']
    # Actual fresh order-three word probabilities versus a literal donor stock
    # with extra copies of one whole word. For a fixed 2 by 2 margin the
    # odds of the two assignments are exactly 1 versus 4, respectively.
    probs,_=synthetic_check()
    a,b,c,d=map(lambda k:Fraction(probs[k]),('pabcdeu','pabcdev','qabcdeu','qabcdev'))
    assert a*d==b*c and all(v>0 for v in (a,b,c,d))
    donor_counts=(4,1,1,1)
    assert donor_counts[0]*donor_counts[3]==4*donor_counts[1]*donor_counts[2]
    output={}
    for w,panel in data.items():
        cells=[c for c in panel['held_margins'] if min(c['training_overlap'])>0]
        null=distribution(cells,1)
        cutoff=next(k for k in sorted(null) if sum(p for i,p in null.items() if i>=k)<=Fraction(1,20))
        def power(odds):
            return sum(p for i,p in distribution(cells,odds).items() if i>=cutoff)
        odds80=next(k for k in range(1,2049) if power(k)>=Fraction(4,5))
        output[w]=dict(cells=len(cells),threshold_hits=cutoff,
                       null_expected_hits=str(sum(k*p for k,p in null.items())),
                       exact_power={str(k):float(power(k)) for k in (1,2,4,8,16)},
                       first_integer_odds_with_80pct=odds80)
    (base/'wheel_tail_resolution.json').write_text(json.dumps(output,indent=2)+'\n')
    print(output)


if __name__=='__main__':main()
