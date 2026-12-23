"""Support under hypothetical sign-count disclosure. Fixed inventions only."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import sys

HERE = Path(__file__).absolute().parent
sys.path.extend(map(str,(HERE,HERE/'dispersion_both')))
import benchmark
import conditional_group_dispersion as one

# Previously assigned layouts, totals, signs (+,-,=), and published invented
# inclusive rejection thresholds (common upper, wide lower). No recalibration.
EXAMPLES = [
    ('ZL',False,148,(14,0,2),21,37),
    ('ZL',True,148,(14,0,2),21,38),
    ('IT',False,532,(22,4,0),31,162),
    ('IT',True,532,(22,4,0),30,152),
]


def options(rows,K):
    den,cells = one.margins(rows,K)
    tables = []
    for row,(counts,points) in zip(rows,cells,strict=True):
        if sum(x>0 for x in row)==1:
            # Ignore nonvariable groups in the disclosed signs, but preserve K.
            k, = [k for k,x in enumerate(row) if x]
            tables.append([(k,0,0,0,0)])
            continue
        base = sum(i*w for i,w in enumerate(row))
        mass = sum(row)
        tables.append([(k,int(k*mass>base),int(k*mass<base),int(k*mass==base),p)
                       for k,p in enumerate(points) if counts[k]])
        assert sum(counts)==den
    return tables


def attain(rows,K,target):
    # Bits are scores. Each state records overlap and sign counts.
    front = {(0,0,0,0):1}
    for table in options(rows,K):
        nxt = defaultdict(int)
        for (k,p,m,z),bits in front.items():
            for hit,i,j,h,t in table:
                if k+hit<=K and p+i<=target[0] and m+j<=target[1] and z+h<=target[2]:
                    nxt[k+hit,p+i,m+j,z+h] |= bits<<t
        front = nxt
    mask = front.get((K,*target),0)
    return {s for s in range(mask.bit_length()) if mask>>s & 1}


def reverse_check(rows,K,target):
    # Independent row order, bit axis (totals) and prefix/suffix product marginals.
    rows = rows[::-1]
    partial = {(0,0,0,0):1}
    mask = (1<<(K+1))-1
    cache = {}
    for index,row in enumerate(rows):
        if row not in cache:
            rest = one.polynomial(rows[:index]+rows[index+1:])
            marginal = {i:x*rest[K-i] for i,x in enumerate(row)
                        if x and 0<=K-i<len(rest) and rest[K-i]}
            mass = sum(marginal.values())
            mean = F(sum(x*y for x,y in marginal.items()),mass)
            var = sum(w*(i-mean)**2 for i,w in marginal.items())/mass
            uniform = F(sum(i*w for i,w in enumerate(row)),sum(row))
            table = []
            for k in marginal:
                a = k-uniform
                point = min(16,(k-mean)**2//var) if var else 0
                table.append((point,int(a>0),int(a<0),int(a==0 and sum(x>0 for x in row)>1),k))
            cache[row] = table
        nxt = defaultdict(int)
        for (s,p,m,t),bits in partial.items():
            for u,i,j,h,k in cache[row]:
                if p+i<=target[0] and m+j<=target[1] and t+h<=target[2]:
                    b = (bits<<k)&mask
                    if b:
                        nxt[s+u,p+i,m+j,t+h] |= b
        partial = nxt
    return {s for (s,*counts),bits in partial.items() if tuple(counts)==target and bits>>K}


def direct(layout):
    # One observation per explicitly labelled assignment, including multiplicities.
    factors = []
    for group in layout:
        strata = [[sum(i<y for i in a) for a in combinations(range(n),q)] for n,y,q in group]
        factors.append([sum(x) for x in product(*strata)])
    uniforms = [F(sum(row),len(row)) for row in factors]
    variable = [i for i,row in enumerate(factors) if min(row)!=max(row)]
    assignments = defaultdict(list)
    for vector in product(*factors):
        assignments[sum(vector)].append(vector)
    rows = one.base(layout)
    count = gaps = 0
    law = {}
    for K,items in assignments.items():
        m = [F(sum(c),len(items)) for c in zip(*items)]
        v = [sum((x-a)**2 for x in c)/len(items) for a,c in zip(m,zip(*items))]
        possibilities = defaultdict(list)
        for vec in items:
            signs = [vec[i]-uniforms[i] for i in variable]
            key = sum(x>0 for x in signs),sum(x<0 for x in signs),signs.count(0)
            s = sum(min(16,(x-a)**2//b) for x,a,b in zip(vec,m,v) if b)
            possibilities[key].append(s)
        for i in range(len(variable)+1):
            for j in range(len(variable)-i+1):
                key = i,j,len(variable)-i-j
                support = set(possibilities[key])
                assert support==attain(rows,K,key)==reverse_check(rows,K,key)
                count += 1
                gaps += int(bool(support) and len(support)<max(support)-min(support)+1)
        law[K] = possibilities
    return count,gaps,law


def check():
    a,b,c,d,e,f = (2,1,1),(4,2,2),(3,3,1),(3,2,2),(4,0,3),(3,1,1)
    total = gaps = 0
    for layout in (((c,),(e,)),((a,),(b,),(c,d)),((a,b),(b,),(a,)),
                   ((a,),(a,),(a,),(a,)),((b,b),(d,),(b,),(e,)),
                   ((d,d),(b,b),(c,a)),((f,),(b,),(a,d)),((b,),)*4):
        n,hits,law = direct(layout)
        total += n
        gaps += hits
    assert gaps>0
    overall = sum(law[4].values(),[])
    selected = law[4][2,2,0]
    assert len(overall)==454 and overall.count(16)==6 and selected==[16]*6
    assert set(overall)=={0,8,16}
    print('direct K/sign cases, gapped supports',total,gaps)
    print('upper size before/within (2,2,0)',F(overall.count(16),len(overall)),F(selected.count(16),len(selected)))


def runs(values):
    out = []
    for v in sorted(values):
        if not out or out[-1][1]+1!=v:
            out.append([v,v])
        else:
            out[-1][1]=v
    return out


def examples():
    for name,uneven,K,counts,u,l in EXAMPLES:
        panels,k = benchmark.frame(name,uneven)
        assert K==k and all(o==0 for o,r in panels)
        rows = [r for o,r in panels]
        scores = attain(rows,K,counts)
        assert scores==reverse_check(rows,K,counts)
        print(name,'uneven' if uneven else 'balanced',len(scores),runs(scores))
        for high,low in ((True,False),(False,True),(True,True),(False,False)):
            print('reject common,wide',high,low,runs({s for s in scores if (s>=u)==high and (s<=l)==low}))


if __name__=='__main__':
    assert __debug__
    check()
    examples()
