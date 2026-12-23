"""E2413 synthetic receipt audit. Recover compatible fold labels by counts alone, without roster rows."""
import hashlib,json,time
from pathlib import Path
from collections import Counter
OUT=Path(__file__).resolve().parents[1]/'reports/remote_word'
def read(w,i=0,arm='shuffle'):
    assert w in ('IT','ZL') and i in range(10) and arm in ('shuffle','copy')
    return json.loads((OUT/f'{arm}-{w}-{i}.json').read_bytes())

D=[read(w) for w in ['IT','ZL']]
Q=set.union(*(set(d['bins']['all']) for d in D))
q=sorted(Q,key=lambda h:hashlib.sha256(('pair-sheet-v1/'+h).encode()).digest())
labels=[''.join(k[0] for k in ['train','validation'] if any(h in d['bins'][k] for d in D)) for h in q]
assert Counter(labels)=={'t':22,'tv':14,'v':9}
sizes=[10,10,10,9,9]
def events(d):
    return [d['summary']['all']['n']-d['fits'][str(f)]['tuning'] for f in range(5)]
def pack(x,y):
    assert 0<=y<8192
    return x*8192+y
w=[pack(*(d['bins']['all'][h]['n'] for d in D)) for h in q]
t=[pack(*z) for z in zip(*(events(d) for d in D))]
assert sum(w)==sum(t) and sum(v%8192 for v in w)<8192

def possible(weights,targets,caps,missing=3):
    # Suffix subset feasibility modulo M. Residues only prune. Every match checks the full sum.
    n=len(weights)
    order=sorted(range(n),key=lambda j:-weights[j])
    W=[weights[j] for j in order]
    m=2**20-3
    mask=(1<<m)-1
    bits=[1]+[0]*max(caps)
    avail=[None]*n
    for i in range(n-1,-1,-1):
        d=W[i]%m
        for j in range(len(bits)-1,0,-1):
            bits[j]|=(bits[j-1]<<d)&mask | (bits[j-1]>>(m-d))
        avail[i]=[x.to_bytes((m+7)//8,'little') for x in bits]
    pref=[0]
    for a in W:pref.append(pref[-1]+a)
    def find(i,k,y,have):
        if not k:
            if y==0:
                yield have
            return
        if i+k>n or pref[i+k]-pref[i]<y or pref[n]-pref[n-k]>y:return
        r=y%m
        if avail[i][k][r//8]&(1<<(r%8)):
            yield from find(i+1,k-1,y-W[i],have|1<<order[i])
            yield from find(i+1,k,y,have)
    for target,cap in zip(targets,caps):
        yield [b for k in range(max(0,cap-missing),cap+1) for b in find(0,k,target,0)]

def compatible(sets):
    # For each fold, keep a bitset of candidate subsets with the required counts.
    have=[]
    for group in sets:
        masks=[0]*45
        for j,b in enumerate(group):
            while b:
                bit=b&-b
                masks[bit.bit_length()-1]|=1<<j
                b-=bit
        have.append(masks)
    possible=[(1<<len(g))-1 for g in sets]
    n=0
    solutions=set()
    path=[]
    # Process known sheets by hash in parallel through sorted T, mixed, V blocks.
    # Any unassigned slot consumes a zero-event sheet, wherever it occurs.
    left=[Counter(labels[i:]) for i in range(46)]
    def visit(i,positions,finish,spare):
        nonlocal n
        n+=1
        if n>12000000:raise RuntimeError('search cap')
        if i==45:
            bits=[sum(1<<j for j,b in enumerate(path) if b==k) for k in range(5)]
            if all(b in g for b,g in zip(bits,sets)):
                solutions.add(tuple(path))
            return
        lab=left[i]
        if finish[1]-positions[1]<lab['tv'] or finish[0]-positions[0]>lab['t']+spare or finish[2]-positions[2]>lab['v']+spare:
            return
        old=possible.copy()
        for f in range(5):
            possible[f]&=~have[f][i]
        forced=[j for j,z in enumerate(possible) if not z]
        if len(forced)<=1:
            for b in {'t':(0,1),'v':(2,1),'tv':(1,)}[labels[i]]:
                for skip in range(min(spare+1,finish[b]-positions[b])):
                    f=(positions[b]+skip)%5
                    if forced and f!=forced[0]: continue
                    retain=old[f]&have[f][i]
                    if not retain:continue
                    before=possible[f]
                    possible[f]=retain
                    positions[b]+=skip+1
                    path.append(f)
                    visit(i+1,positions,finish,spare-skip)
                    path.pop()
                    positions[b]-=skip+1
                    possible[f]=before
        possible[:]=old
    for train in range(21,26):
        for val in range(1,13):
            visit(0,[0,train,48-val],[train,48-val,48],3)
    return solutions,n

def solve():
    from itertools import combinations
    weights=[1,2,4,7,11,17,21,26,33]
    for k,opts in enumerate(possible(weights,list(range(1,61)),[5]*60),1):
        assert sorted(opts)==sorted(sum(1<<i for i in s) for n in range(2,6) for s in combinations(range(9),n) if sum(weights[i] for i in s)==k)
    sets=list(possible(w,t,sizes))
    print('candidates',[len(z) for z in sets],flush=True)
    options,n=compatible(sets)
    print('nodes, distinct mappings',n,len(options),flush=True)
    assert len(options)==1
    return dict(zip(q,options.pop()))

if __name__=='__main__':
    assert __debug__
    print(Counter(solve().values()))
