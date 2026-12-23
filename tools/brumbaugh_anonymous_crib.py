"""Exact dictionary inversions under anonymous globally permuted numeral classes."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from time import process_time
import json
from tools.brumbaugh_numbers import normalized, outputs


def pattern(seq):
    return tuple(seq.index(x) for x in seq)


def constraints(cipher, digits):
    if len(cipher)!=len(digits):
        return None
    mapping=dict(zip(cipher,digits))
    if any(mapping[c]!=d for c,d in zip(cipher,digits)) or len(set(mapping.values()))!=len(mapping):
        return None
    return mapping


def compatible(mapping,cipher,digits):
    # The input bucket already guarantees identical within-target equality relations.
    used=set(mapping.values())
    return all(mapping[c]==d if c in mapping else d not in used for c,d in zip(cipher,digits))


def test():
    strings=[''.join(s) for s in product('abc',repeat=2)]
    keys=[dict(zip('abc',p)) for p in permutations('123')]
    for crib in strings:
        for q in strings:
            for k in keys:
                grant=''.join(k[c] for c in crib)
                m=constraints(crib,grant)
                assert m is not None
                exact={''.join(p[c] for c in q) for p in keys if all(p[c]==d for c,d in zip(crib,grant))}
                got={''.join(z) for z in product('123',repeat=2) if pattern(q)==pattern(z) and compatible(m,q,z)}
                assert got==exact


def status(n):
    return 'zero' if n==0 else 'one' if n==1 else 'several'


def grade(rows, target_id, target_name):
    ids={r[0] for r in rows}
    names={r[1] for r in rows}
    assert target_id in ids and target_name in names
    return ('entry_'+status(len(ids)), 'spelling_'+status(len(names)),
            'absent_entry_'+status(len(ids-{target_id})),
            'absent_spelling_'+status(len(names-{target_name})))


def run():
    test()
    start=process_time()
    path=Path('results/preparation/brumbaugh_numeral_control.json')
    source=json.loads(path.read_bytes())
    excluded=set(map(tuple,source['exposed']))
    rows=[(i,normalized(n),next(iter(outputs(normalized(n),False)))) for i,n in source['inventory']]
    selected=[r for r,orig in zip(rows,source['inventory']) if tuple(orig) not in excluded]
    handles=sorted('QWERTYUIO',key=lambda c:sha256(('dec04-class/'+c).encode()).digest())
    hide=str.maketrans(dict(zip('123456789',handles)))
    bylen=defaultdict(list);byshape=defaultdict(list)
    for r in rows:
        bylen[len(r[2])].append(r)
        byshape[pattern(r[2])].append(r)
    baselines=defaultdict(Counter);weighted=defaultdict(Counter)
    paired=defaultdict(Counter);skips=Counter();targets=[]
    for target,spelling,digits in selected:
        masked=digits.translate(hide)
        bucket=byshape[pattern(masked)]
        length_grade=grade(bylen[len(masked)],target,spelling)
        zero_grade=grade(bucket,target,spelling)
        baselines['length'].update(length_grade);baselines['pattern'].update(zero_grade)
        hits=Counter()
        for ci,cn,cd in selected:
            if ci==target or cn==spelling:
                skips['same_entry_identical_offer' if ci==target and cn==spelling else
                      'same_entry_different_alias' if ci==target else 'different_entry_same_spelling']+=1
                continue
            crib=constraints(cd.translate(hide),next(iter(outputs(cn,False))))
            feasible=[r for r in bucket if compatible(crib,masked,r[2])]
            calls=grade(feasible,target,spelling)
            for label in ('all','same_edition' if ci[0]==target[0] else 'cross_edition'):
                paired[label].update(calls);paired[label]['pairs']+=1
                paired[label]['new_entry']+=calls[0]=='entry_one' and zero_grade[0]!='entry_one'
                paired[label]['new_spelling']+=calls[1]=='spelling_one' and zero_grade[1]!='spelling_one'
            hits.update(calls);hits['pairs']+=1
        targets.append(dict(entry=target,spelling=spelling,zero=zero_grade,length=length_grade,cribs=dict(hits)))
        for key in length_grade:weighted['length'][key]+=hits['pairs']
        for key in zero_grade:weighted['pattern'][key]+=hits['pairs']
        if process_time()-start>60:raise TimeoutError('CPU cap')
    assert len(selected)**2==sum(skips.values())+paired['all']['pairs']
    return dict(input_sha256=sha256(path.read_bytes()).hexdigest(),queries=len(selected),
                pairs=paired,excluded_pairs=skips,zero=baselines,weighted_zero=weighted,targets=targets,
                distinct_queried_entries=len({r[0] for r in selected}),
                distinct_queried_spellings=len({r[1] for r in selected}))


if __name__=='__main__':
    r=run()
    Path('results/preparation/brumbaugh_anonymous_crib.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print({k:v for k,v in r.items() if k!='targets'})
