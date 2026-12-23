"""Joint fixed-inventory/position reference. No source reads or fitting."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import combinations,product,permutations


def edge(a,b):return (a>>1)*(b&1)-(a&1)*(b>>1)


def current(ws,flags):return sum(edge(flags[a],flags[b]) for a,b in zip(ws,ws[1:]))-edge(flags[ws[0]],flags[ws[-1]])


def geometry(rows,audit=False,cap=200000):
    out=[]
    if not audit:
        bins=defaultdict(list)
        for i,r in enumerate(rows):bins[r['group'],len(r['states'])].append(i)
        for indices in bins.values():
            for i,j in combinations(indices,2):
                bylength=defaultdict(list)
                for p in range(1,len(rows[i]['states'])-1):
                    if rows[i]['lengths'][p]==rows[j]['lengths'][p]:bylength[rows[i]['lengths'][p]].append(p)
                for ps in bylength.values():
                    for p,q in combinations(ps,2):
                        out.append((i,j,p,q));assert len(out)<=cap,'GEOMETRY_CAP'
    else:
        bins=defaultdict(list)
        for i,r in enumerate(rows):
            for p,q in combinations(range(1,len(r['states'])-1),2):
                if r['lengths'][p]==r['lengths'][q]:bins[r['group'],len(r['states']),p,q,r['lengths'][p]].append(i)
        for (_,_,p,q,_),indices in bins.items():
            for i,j in combinations(indices,2):
                out.append((i,j,p,q));assert len(out)<=cap,'GEOMETRY_CAP'
    return sorted(out)


def active(state,r,flags):
    i,j,p,q=r;a,b=flags[state[i][p]],flags[state[i][q]]
    return a!=b and flags[state[j][p]]==b and flags[state[j][q]]==a


def apply(state,r,flags):
    if not active(state,r,flags):return False
    i,j,p,q=r
    for k in (i,j):state[k][p],state[k][q]=state[k][q],state[k][p]
    return True


def invariants(state,rows,flags):
    lines=[];cells=Counter()
    for ws,r in zip(state,rows,strict=True):
        lines.append((tuple(sorted(Counter(ws).items())),ws[0],ws[-1]))
        for p,w in enumerate(ws):cells[r['group'],len(ws),p,r['lengths'][p],flags[w]]+=1
    return lines,cells


def delta(state,r,flags,audit=False):
    i,j,p,q=r
    if not active(state,r,flags):return 0
    if audit:
        before=current(state[i],flags)+current(state[j],flags)
        altered=[list(ws) for ws in state];apply(altered,r,flags)
        return current(altered[i],flags)+current(altered[j],flags)-before
    slots=sorted({p-1,p,q-1,q})
    before=sum(edge(flags[state[k][t]],flags[state[k][t+1]]) for k in (i,j) for t in slots)
    def word(k,t):return state[k][q if t==p else p if t==q else t]
    after=sum(edge(flags[word(k,t)],flags[word(k,t+1)]) for k in (i,j) for t in slots)
    return after-before


def multiply(A,B):return [[sum((a*b for a,b in zip(row,col)),F()) for col in zip(*B)] for row in A]


def selfcheck():
    # Three rows with two body positions: three-state exact conditional fiber.
    flags=[0,0,1,2, 1,0,1,3, 2,0,1,0]
    rows=[dict(group='invented',states=[4*i,4*i+1,4*i+2,4*i+3],lengths=[1]*4) for i in range(3)]
    rows[0]['states'][1:3]=rows[0]['states'][1:3][::-1]
    original=[r['states'][:] for r in rows];inv=invariants(original,rows,flags)
    rect=geometry(rows);assert rect==geometry(rows,True) and len(rect)==3
    fiber=[]
    for mask in product((0,1),repeat=3):
        state=[r['states'][:] for r in rows]
        for i,b in enumerate(mask):
            if b:state[i][1:3]=state[i][1:3][::-1]
        if invariants(state,rows,flags)==inv:fiber.append(state)
    assert len(fiber)==3
    K=[];moves=0
    for state in fiber:
        row=[F()]*len(fiber);row[fiber.index(state)]+=F(1,2)
        for r in rect:
            changed=[ws[:] for ws in state];d=delta(state,r,flags);assert d==delta(state,r,flags,True)
            yes=apply(changed,r,flags);assert invariants(changed,rows,flags)==inv
            assert sum(current(w,flags) for w in changed)-sum(current(w,flags) for w in state)==d
            again=[ws[:] for ws in changed];assert apply(again,r,flags)==yes and again==state
            row[fiber.index(changed)]+=F(1,2*len(rect));moves+=yes
        K.append(row)
    assert moves>0
    # Exact normalized bridge probabilities and exhaustive inclusive rank bounds.
    kernels=[K,[[F(i==j) for j in range(3)] for i in range(3)],[[F(1,2),F(1,2),F()],[F(1,2),F(1,2),F()],[F(),F(),F(1)]]]
    checks=0
    for matrix in kernels:
        for m in (1,2,3):
            Q=matrix
            for _ in range(m-1):Q=multiply(Q,matrix)
            assert all(sum(row)==1 for row in Q) and all(Q[x][y]==Q[y][x] for x in range(3) for y in range(3))
            for scores in ([0,1,2],[0,0,1],[1,1,1]):
                mass=F();errors=[F(),F(),F()]
                for x,y,z1,z2 in product(range(3),repeat=4):
                    p=F(1,3)*Q[x][y]*Q[y][z1]*Q[y][z2]
                    assert p==F(1,3)*Q[y][x]*Q[y][z1]*Q[y][z2]
                    # Swap observation with either reference, conditional on hub.
                    assert p==F(1,3)*Q[z1][y]*Q[y][x]*Q[y][z2]
                    rank=1+(scores[z1]>=scores[x])+(scores[z2]>=scores[x]);mass+=p
                    for k in range(1,4):
                        if rank<=k:errors[k-1]+=p
                assert mass==1 and all(v<=F(k,3) for k,v in enumerate(errors,1));checks+=1
    # Nonuniform line lengths and geometry, exhaustive producer/auditor agreement.
    for seed in range(32):
        rs=[dict(group=str(i%2),states=list(range(6)),lengths=[1+(seed+i+3*p+p*p)%3 for p in range(6)]) for i in range(7)]
        assert geometry(rs)==geometry(rs,True)
    exercised=0
    for seed in range(128):
        fs=[(seed+3*w+w*w//3)%4 for w in range(24)]
        rs=[dict(group='synthetic',states=list(range(8*i,8*i+8)),lengths=[2]*8) for i in range(3)]
        ss=[r['states'][:] for r in rs];iv=invariants(ss,rs,fs)
        for r in geometry(rs):
            d=delta(ss,r,fs);assert d==delta(ss,r,fs,True)
            after=[w[:] for w in ss];apply(after,r,fs);assert invariants(after,rs,fs)==iv
            assert sum(current(w,fs) for w in after)-sum(current(w,fs) for w in ss)==d
            exercised+=active(ss,r,fs)
    assert exercised>100
    try:geometry(rows,cap=1)
    except AssertionError:pass
    else:raise AssertionError('geometry cap accepted')
    return dict(exact_fiber_states=len(fiber),bridge_rank_cases=checks,synthetic_active_replays=exercised,symmetric_lazy_kernel=True,disconnected_identity_valid=True,exact_rank_ties_conservative=True,whole_word_involution=True,all_invariants=True,independent_geometry=True,independent_current_delta=True,geometry_cap_refused=True)


if __name__=='__main__':
    import json
    print(json.dumps(selfcheck(),sort_keys=True))
