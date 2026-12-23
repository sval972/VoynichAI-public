"""Pure invented contribution graph. No file, source, catalog or hand reader."""
from dataclasses import dataclass,replace
from itertools import product,combinations
from collections import defaultdict
from random import Random

CELLS=tuple(product(('A','B'),('X','Y')))

@dataclass(frozen=True,order=True)
class Link:
    person:str
    subject:str
    carrier:str
    repository:str
    origin:str
    locus:str
    # Pending evidence remains available only in the optimistic relation.
    identity:str='yes'
    writer:str='yes'
    topic:str='yes'
    independent:str='yes'
    scoped:str='yes'

def incidence(links,possible=False):
    rows=set(links)
    owners={}
    for r in rows:
        if (r.person,r.subject) not in CELLS or not all(isinstance(t,str) and t for t in
           (r.repository,r.origin,r.carrier,r.locus)):raise ValueError('unresolved physical roster')
        if owners.setdefault(r.carrier,r.repository)!=r.repository:raise ValueError('carrier assigned twice')
        if not all(t in ('yes','no','?') for t in (r.identity,r.writer,r.topic,r.independent,r.scoped)):
            raise ValueError('bad evidence status')
    allowed={'yes','?'} if possible else {'yes'}
    return tuple(tuple(sorted(r for r in rows if (r.person,r.subject)==cell and
                {r.identity,r.writer,r.topic,r.independent,r.scoped}<=allowed)) for cell in CELLS)

def obstruction(ns,k):
    # Hall on k slots per cell: if any subset fails, completing its occupied cells also fails.
    for i in range(1,len(ns)+1):
        for c in combinations(range(len(ns)),i):
            pool=set().union(*(ns[j] for j in c))
            if len(pool)<k*i:return c,sorted(pool)
    return None

def solve(choices,k=1,separate=()):
    if len(choices)!=4 or k not in (1,2) or not set(separate)<={'repository','origin'}:
        raise ValueError('unsupported allocation')
    ns=[{r.carrier for r in c} for c in choices]
    fail=obstruction(ns,k)
    if fail:return dict(ok=False,deficit=fail)
    # Slots on one side are assigned before the other. Exhaust every first allocation.
    def one(side):
        for solution in product(*side):
            if len({r.carrier for r in solution})==4:yield solution
    refused=[]
    for a in one(choices):
        if k==1:return dict(ok=True,packs=(a,))
        taken={r.carrier for r in a}
        blocks={s:{getattr(r,s) for r in a} for s in separate}
        other=[[r for r in col if r.carrier not in taken and
                all(getattr(r,s) not in bad for s,bad in blocks.items())] for col in choices]
        d=obstruction([{r.carrier for r in col} for col in other],1)
        if not d:return dict(ok=True,packs=(a,next(one(other))))
        refused.append((a,d))
    assert k==2 and separate and refused
    return dict(ok=False,all_first=refused)

def enumerate_packs(groups,k,sep):
    # Independent DFS assigns alternating first/second slots, inspecting prior choices directly.
    slots=[(i,j) for i in sorted(range(4),key=lambda i:len(groups[i])) for j in range(k)]
    stack=[]
    def rec():
        if len(stack)==len(slots):return True
        i,j=slots[len(stack)]
        for r in groups[i]:
            if any(r.carrier==p.carrier or (side!=j and any(getattr(r,s)==getattr(p,s) for s in sep))
                   for p,side in stack):continue
            stack.append((r,j))
            if rec():return True
            stack.pop()
        return False
    return rec()

def verify(rows,possible=False):
    choices=incidence(rows,possible)
    ans=[]
    for k,sep in [(1,()),(2,()),(2,('repository',)),(2,('origin',)),(2,('repository','origin'))]:
        z=solve(choices,k,sep)
        assert z['ok']==enumerate_packs(choices,k,sep)
        if z['ok']:
            packs=z['packs']
            assert len(packs)==k and len({x.carrier for p in packs for x in p})==4*k
            assert all(tuple((x.person,x.subject) for x in p)==CELLS for p in packs)
            for s in sep:assert not set(getattr(x,s) for x in packs[0])&set(getattr(x,s) for x in packs[1])
        elif 'deficit' in z:
            cells,pool=z['deficit']
            assert set(pool)=={v.carrier for i in cells for v in choices[i]} and len(pool)<k*len(cells)
        else:
            first={x for x in product(*choices) if len({a.carrier for a in x})==4}
            assert first and first=={a for a,d in z['all_first']}
            for a,(indices,pool) in z['all_first']:
                assert len(pool)<len(indices) and set(pool)=={x.carrier for i in indices for x in choices[i]
                    if all(x.carrier!=v.carrier and all(getattr(x,s)!=getattr(v,s) for s in sep) for v in a)}
        ans.append(int(z['ok']))
    return ''.join(map(str,ans))

def link(i,n):
    return Link(*CELLS[i],str(n),'r'+str(n//4),'s'+str(n//4),f'u{n}-{i}')

def fixtures():
    # Each volume contains both persons and both topics. Different contributions.
    first=[link(i,i) for i in range(4)]
    diagonal=[link(i,n) for i,n in zip([0,3,0,3],range(4))]
    meta=lambda rs:[({x.person for x in rs[j:j+2]},{x.subject for x in rs[j:j+2]}) for j in (0,2)]
    yes=[first[i] for i in (0,3,1,2)]
    assert meta(yes)==meta(diagonal) and verify(yes)=='10000' and verify(diagonal)=='00000'
    wide=[link(i%4,i) for i in range(8)]
    assert verify(wide)==verify(list(reversed(wide))*2)=='11111'
    assert verify([replace(x,carrier='u'+x.carrier,origin='o'+x.origin,repository='b'+x.repository) for x in wide])=='11111'
    names={'Al':'A','A.':'A','Beth':'B'}
    assert verify([replace(x,person=names['Beth' if x.person=='B' else ('Al' if i%2 else 'A.')]) for i,x in enumerate(wide)])=='11111'
    assert verify([replace(x,origin='copy-root') for x in wide])=='11100'
    assert verify([replace(x,repository='one') for x in wide])=='11010'
    for field in ('identity','writer','topic','independent','scoped'):
        # Local scribe number, disputed copying, work-only evidence, derived identity, volume-only.
        q=[replace(wide[0],**{field:'?'})]+wide[1:]
        assert (verify(q),verify(q,True))==('10000','11111')
        q=[replace(first[0],**{field:'no'})]+first[1:]
        assert verify(q,True)=='00000'
    assert verify([replace(first[0],carrier='1',locus='fold.a.b')]+first[1:])=='00000'
    # Enough carriers in total, every pair and triple has two slots per cell except triple 012.
    hall=[link(i,j) for i in range(3) for j in range(5)]+[link(3,j) for j in range(5,8)]
    assert verify(hall)=='10000'
    assert solve(incidence(hall),2)['deficit']==((0,1,2),list('01234'))
    for bad in [replace(first[0],carrier=''),replace(first[1],repository='bad')]:
        try:incidence(first+[bad])
        except ValueError:continue
        raise AssertionError
    rng=Random(244812)
    for n in range(8,13):
        for _ in range(8):
            rows=[replace(link(i,j),origin='s'+str((i+j)%4)) for i in range(4) for j in range(n) if rng.random()<.24]
            verify(rows)
    print('paired histories, aliases, incomplete evidence, carrier conflicts, copied sources and 40 larger designs passed')

def small():
    # All labelled 4-cell x 4-carrier matrices, including empty rows/columns.
    # Direct permutation oracle; second allocation checked with four private extra carriers.
    from itertools import permutations
    perms=list(permutations(range(4)))
    options=[[tuple(link(i,j) for j in range(4) if mask>>j&1) for mask in range(16)] for i in range(4)]
    ext=[tuple(col+(link(i,4+i),) for col in row) for i,row in enumerate(options)]
    count=0
    for masks in product(range(16),repeat=4):
        ok=any(all(masks[i]>>p[i]&1 for i in range(4)) for p in perms)
        choices=tuple(options[i][mask] for i,mask in enumerate(masks))
        assert solve(choices)['ok']==ok
        plus=tuple(ext[i][mask] for i,mask in enumerate(masks))
        # Eight slots require all four private carriers, hence a permutation of the other four.
        assert solve(plus,2)['ok']==ok
        assert solve(plus,2,('origin','repository'))['ok']==ok
        count+=ok
    print('all 65536 patterns and private extensions passed;',count,'feasible')
if __name__=='__main__':
    assert __debug__
    fixtures()
    small()
