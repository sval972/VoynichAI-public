"""J-K. Anonymous equality counts, with permutations on inventions only."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations, product
from math import factorial, prod, comb
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from archived_dimensions import need
from archive_scale import offline, joined

NAMES = ('blocks','singleton_records','ambiguous_records','largest_block',
         'object_assignments','height_assignments','records_in_mixed_blocks','max_changed',
         'selected_height','arbitrary_height','selected_object','arbitrary_object',
         'refused','undetected_height_change','undetected_same_height')


def counts(groups):
    n=sum(c.total() for c in groups)
    out=Counter()
    out['height_assignments']=out['object_assignments']=1
    out['refused']=comb(n,2)
    for c in groups:
        m=c.total()
        top=max(c.values())
        out['blocks']+=1
        out['singleton_records' if m==1 else 'ambiguous_records']+=m
        out['largest_block']=max(m,out['largest_block'])
        out['object_assignments']*=factorial(m)
        out['height_assignments']*=factorial(m)//prod(factorial(v) for v in c.values())
        out['max_changed']+=min(m,2*(m-top))
        out['selected_object']+=m-1
        out['selected_height']+=m-top
        if m>1:
            out['arbitrary_object']=n-1
        if len(c)>1:
            out['arbitrary_height']=n-1
            out['records_in_mixed_blocks']+=m
        same=sum(comb(v,2) for v in c.values())
        out['refused']-=comb(m,2)
        out['undetected_height_change']+=comb(m,2)-same
        out['undetected_same_height']+=same
    need(sum(out[k] for k in NAMES[-3:])==comb(n,2))
    return out


def verify_toy(toy):
    # Exhaust all block-preserving object permutations and all retained subsets.
    labels = [i for i,g in enumerate(toy) for _ in g]
    heights = tuple(h for g in toy for h in g)
    theory = counts([Counter(g) for g in toy])
    ids = tuple(range(len(labels)))
    allowed = [(p,tuple(heights[j] for j in p)) for p in permutations(ids)
               if all(labels[i]==labels[j] for i,j in enumerate(p))]
    need(len(allowed)==theory['object_assignments'])
    need(len({h for _,h in allowed})==theory['height_assignments'])
    need(max(sum(a!=b for a,b in zip(heights,h)) for _,h in allowed)==theory['max_changed'])
    for name,x in (('object',0),('height',1)):
        possible,guaranteed=[],[]
        for k in range(len(ids)+1):
            unique=[]
            for keep in combinations(ids,k):
                feasible = {p[x] for p in allowed if all(p[0][i]==i for i in keep)}
                unique.append(len(feasible)==1)
            if any(unique):
                possible.append(k)
            if all(unique):
                guaranteed.append(k)
        need(min(possible)==theory['selected_'+name] and min(guaranteed)==theory['arbitrary_'+name])


def tests():
    for n in range(1,6):
        for seq in product(range(2),repeat=n):
            verify_toy([seq])
    for toy in (['ab','ab','c'],['abcde'],['aabbcc'],['a','b','c'],
                ['aaa','bb'],['aaabc'],['ab','aaa'],['aabc','cd']):
        verify_toy(toy)


def calculate(data):
    rows = tuple(data.values())
    out = [joined('shared',*NAMES)]
    cases = (('none', lambda t:None, lambda u,v:True),
             ('ratio', lambda t:Fraction(t[3],t[2]),lambda u,v:u[3]*v[2]==u[2]*v[3]),
             ('extents',lambda t:t[2:4],lambda u,v:u[2]==v[2] and u[3]==v[3]),
             ('rectangle',lambda t:t[:4],lambda u,v:all(u[j]==v[j] for j in range(4))))
    for name,key,same in cases:
        groups=defaultdict(Counter)
        for t in rows:
            groups[key(t)][t[4]]+=1
        outcounts=counts(list(groups.values()))
        direct=Counter(0 if not same(u,v) else 1 if u[4]!=v[4] else 2
                       for u,v in combinations(rows,2))
        need(tuple(direct[j] for j in range(3))==tuple(outcounts[k] for k in NAMES[-3:]))
        out.append(joined(name,*(outcounts[k] for k in NAMES)))
    return '\n'.join(out)+'\n'


if __name__=='__main__':
    try:
        offline(tests,calculate,'links.tsv')
    except Exception:
        sys.exit('archive linkage check refused')
