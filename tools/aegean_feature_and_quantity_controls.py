"""Exposed vessel matches and exact unknown-weight accounting counterexamples."""
from collections import Counter
from itertools import permutations, product
from pathlib import Path
import json

OUT = Path('results/preparation/20261203_aegaean')

def leave_one_out(keys, answers):
    totals = Counter()
    for i, key in enumerate(keys):
        votes = Counter(a for j, a in enumerate(answers) if i != j and key == keys[j])
        best = [a for a in votes if votes[a] == max(votes.values())]
        if len(best) != 1:
            totals['abstain'] += 1
        else:
            totals['correct' if answers[i] == best[0] else 'wrong'] += 1
    return {k:totals[k] for k in ('correct','wrong','abstain')}

def bounds():
    # Entries are ordered as on Ta 641.2–3. IDs are local and carry no gloss.
    handles = [4,3,4,3,0]
    results = {k:leave_one_out(v,handles) for k,v in {
        'descriptor':[1,2,1,3,4], 'noun':[1,2,1,1,1], 'noun_and_size':[1,2,3,3,3],
        'printed_row':[2,2,2,3,3], 'position_among_enrolled_per_row':[1,2,3,1,2],
        'tally':[1,2,1,1,1], 'class':['202']*5}.items()}
    assert results['descriptor']=={'correct':2,'wrong':0,'abstain':3}
    apertures=json.loads((OUT/'vessel_apertures.json').read_bytes())
    observed_by_handle=[3,3,0,4,4]
    assert all(handles[r['index']-1]==observed_by_handle[r['handle']] for r in apertures)
    swaps=[list(x) for x in permutations(handles[2:])]
    assert len(swaps)==6 and swaps.count(handles[2:])==1
    # Unit, horizontal and round signs. Two increasing positive systems.
    def value(counts,weights):
        return sum(c*w for c,w in zip(counts,weights,strict=True))
    five_units=(5,0,0)
    one_horizontal=(0,1,0)
    for h in (5,10):
        assert value(five_units,(1,h,100))==5
        assert (value(one_horizontal,(1,h,100))==5)==(h==5)
    # Finite list is exhaustive because all weights >= 1 at this normalization.
    five_answers={}
    for h in (5,10):
        five_answers[h]=[v for v in product(range(6),repeat=3) if value(v,(1,h,100))==5]
    # Sensitivities ONLY, using the indicated full editorial/drawing readings.
    assert 4*10+26==6*10+6
    assert 9*10+21==111 and 100+10==110 and 101+10==111
    small_list=[(2,1,0),(2,1,0),(6,0,0),(4,2,0),(5,0,0),(3,0,0),(4,0,0)]
    reassigned=small_list.copy()
    reassigned[4],reassigned[5]=reassigned[5],reassigned[4]
    pooled=tuple(map(sum,zip(*small_list,strict=True)))
    assert pooled==tuple(map(sum,zip(*reassigned,strict=True)))==(26,4,0)
    for h,forecast in [(5,(1,9,0)),(10,(6,6,0))]:
        assert value(pooled,(1,h,100))==value(forecast,(1,h,100))
    assert sum([1]*10)!=1
    return dict(pylos_exposed_leave_one_out=results, matched_three_permutations=swaps,
        five_unit_answers=five_answers, unit_order=['upright','horizontal','round'],
        five_unit_information='Same input strokes under (1,5,100) and (1,10,100).',
        accounting_order_control='All permutations of a fixed multiset give the same sum for every positive weight vector.')
if __name__=='__main__':
    (OUT/'controls.json').write_text(json.dumps(bounds(),indent=2)+'\n',encoding='utf8')

