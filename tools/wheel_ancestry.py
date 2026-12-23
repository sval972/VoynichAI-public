"""Named source-only closure; no corpus reader. The pinned JavaScript is inspected, never run."""
from collections import Counter
from itertools import product
from pathlib import Path
import json
import re
from tools.rybak_fresh_wheel_exchange import SOURCE, fresh_inventory


def main():
    fresh,rows=fresh_inventory()
    source=SOURCE.read_text(encoding='utf8')
    suffix=re.findall(r"t:'([^']+)'",source.split('const SUF  = [')[1].split('];')[0])
    assert all(suffix) and '∅' in suffix
    replacements=[s.replace('∅','') for s in suffix]
    markers=set(''.join(fresh))-set(''.join(replacements))
    assert markers==set('chqkst')
    project=lambda w:''.join(c for c in w if c in markers)
    def subs(s):
        return {''.join(c for c,take in zip(s,bits) if take) for bits in product((0,1),repeat=len(s))}
    language=set.union(*(subs(project(w)) for w in fresh))
    assert max(map(len,language))==2
    def edited(w,k,r):
        return w[:k]+r+w[k+1:] if len(w)>2 else w
    # A constructive basis of witnesses for every allowed projection: replace
    # the undesired inherited letters with y, keeping the guard true.
    realized={project(w) for w in fresh}
    for w in fresh:
        if len(w)>2:
            for bits in product((0,1),repeat=len(project(w))):
                seq=iter(bits); form=''.join('y' if c in markers and not next(seq) else c for c in w)
                realized.add(project(form))
        for k in range(len(w)):
            assert all(project(edited(w,k,r)) in language for r in replacements)
    assert realized==language
    # Independently scan the original triple list for an embedding of each
    # projected string in order. Compare all words through length three.
    def passes(s):
        for *_,w,_ in rows:
            j=0
            for c in w:
                if j<len(s) and c==s[j]:j+=1
            if j==len(s):return True
        return False
    for n in range(4):
        for s in map(''.join,product(sorted(markers),repeat=n)):assert passes(s)==(s in language)
    assert not passes(project('qotchy'))
    # Changing the replacement inventory allows an otherwise impossible qqq.
    assert 'qoy' in fresh or any(w.startswith('q') and len(w)>2 for w in fresh)
    start=next(w for w in fresh if w.startswith('q') and len(w)>2)
    modified=edited(edited(start,1,'q'),2,'q')
    assert not passes(project(modified))
    singleton={w for w in fresh if len(w)==1}
    assert singleton=={'k','o','y'} and '' in fresh
    released=json.loads(Path('results/preparation/20261128_wheel_exchange.json').read_text())
    archived={row[3] for row in released['triples']}
    assert archived==set(released['surfaces'])==set(fresh)
    summary=json.loads(Path('results/E205/v1/length_summary.json').read_text())
    for witness in ('ZL','IT'):
        types=summary[witness+'_strict-v1']['1']['v2']['types']
        assert types==9
        for display,shortfall in [(False,6),(True,5)]:
            capacity=sum(len(w)==1 for w in archived)+int(display)
            assert types-capacity==shortfall
    # Short, multi-generation histories with eight-word eviction and copying.
    import random
    rng=random.Random(240203);bank=sorted({w or '∅' for w in fresh})
    checked=0
    for _ in range(100):
        history=[]
        for j in range(40):
            if len(history)>3 and rng.randrange(2):
                donor=rng.choice(history[-8:])
                w=edited(donor,rng.randrange(len(donor)),rng.choice(replacements))
                if len(w)==1:assert w==donor
            else:w=rng.choice(bank)
            assert project(w) in language
            history.append(w);checked+=1
    result=dict(triples=len(rows),fresh=len(fresh),replacement_letters=''.join(sorted(set(''.join(replacements)))),
                inherited_letters=''.join(sorted(markers)),projections=sorted(language),singleton=sorted(singleton),
                with_marker=len(singleton)+1,synthetic_history_tokens=checked,
                nine_type_shortfall=[9-len(singleton),8-len(singleton)],published_projection=project('qotchy'))
    Path('results/preparation/wheel_ancestry.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':main()
