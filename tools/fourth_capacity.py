"""Exposed inventory only. No ciphertexts, predictions or grades. Aggregate capacities."""
import hashlib
import itertools
import json
from functools import lru_cache
from pathlib import Path
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
PIN = '83639c8a7fb2a7e21f12b938cdfa93ec5e73a26975ec8a1107226102a3a2e97c'


def capacity(items, limit):
    yes, no = ([i for i, (hit, _) in enumerate(items) if hit==v] for v in [True,False])
    for subset in (yes,no):
        subset.sort(key=lambda i: -items[i][1])
    n,s = len(items),len(yes)
    maximum = -1
    table = []
    for g in range(min(limit,n//4,s//2)+1):
        best = -1
        for t in range(max(0,g-len(no)),min(g,s-2*g)+1):
            target = yes[:t]+no[:g-t]
            points = sum(items[i][1] for i in target)
            best = max(best,points)
            if points>maximum:
                maximum = points
                # Construct and check an actual disjoint schedule without exporting identities.
                pairs = yes[t:t+2*g]
                free = sorted(set(range(n))-set(target)-set(pairs))
                assert len(free)>=g
                schedule = [(pairs[2*j],pairs[2*j+1],free[j],target[j]) for j in range(g)]
                assert len({i for block in schedule for i in block})==4*g
                assert all(sum(items[i][0] for i in block[:3])>=2 for block in schedule)
                assert sum(items[block[3]][1] for block in schedule)==maximum
                solution = dict(groups=g,supported_targets=t,target_widths=[items[i][1] for i in target])
        assert best>=0
        table.append(best)
    return dict(entries=n,supported=s,limit=limit,maximum=maximum,by_groups=table,
                supported_widths=sorted((items[i][1] for i in yes),reverse=True),
                unsupported_widths=sorted((items[i][1] for i in no),reverse=True),schedule=solution)


def brute(items,limit):
    @lru_cache(None)
    def visit(left,g):
        best = 0
        if g and len(left)>=4:
            for t in left:
                for a,b,c in itertools.combinations(left-{t},3):
                    if sum(items[i][0] for i in (a,b,c))>=2:
                        best = max(best,items[t][1]+visit(left-{a,b,c,t},g-1))
        return best
    return visit(frozenset(range(len(items))),limit)


def check():
    count = 0
    for n in (3,4,5,8):
        for mask in itertools.product((False,True),repeat=n):
            items = [(u,1+(i*3+int(u)*5)%7) for i,u in enumerate(mask)]
            for k in range(1,n//4+1 if n>=4 else 2):
                assert capacity(items,k)['maximum']==brute(items,k)
                count += 1
    print(count,'checked')


def word(s):
    z = ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if c!=' ' and not unicodedata.combining(c))
    assert z.isascii() and z.isalpha()
    return z


def analyse():
    raw = (ROOT/'results/preparation/brumbaugh_numeral_control.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==PIN
    d = json.loads(raw)
    skip = set(map(tuple,d['exposed']))
    originals,variants,banks = {},{},dict(M=set(),P=set())
    for rid,s in d['inventory']:
        w = word(s)
        banks[rid[0]].add(w)
        variants.setdefault(rid,set()).add(w)
        if (rid,s) not in skip:
            originals.setdefault(rid,w)
    assert len(originals)==275
    results = {}
    for group,limit in [('M',18),('P.20',23),('P.27',26)]:
        other = banks['P' if group=='M' else 'M']
        subset = [r for r in originals if r.rsplit('.',1)[0]==group]
        assert len(subset)//4==limit
        results[group] = {}
        for mode in ('fixed','aliases'):
            items = [((originals[r] in other if mode=='fixed' else bool(variants[r]&other)),
                      len(originals[r])) for r in subset]
            results[group][mode] = capacity(items,limit)
    out = ROOT/'results/preparation/fourth_capacity.json'
    with out.open('x',encoding='ascii') as f:
        json.dump(dict(pin=PIN,results=results),f,sort_keys=True,indent=1)
        f.write('\n')
    for group,records in results.items():
        for mode,v in records.items():
            print(group,mode,v['supported'],v['by_groups'],v['schedule'])


if __name__=='__main__':
    import sys
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    {'test':check,'count':analyse}[sys.argv[1]]()
