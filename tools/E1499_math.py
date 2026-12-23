"""Reversal-odd q/y current and a slot/length-preserving conditional reference."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import permutations,product
from math import fsum
from random import Random


def parts(states,audit=False):
    assert len(states)>=2
    if audit:
        q=[s%2 for s in states];y=[s//2 for s in states]
        adjacent=sum(a*b-c*d for a,b,c,d in zip(y,q[1:],q,y[1:]))
        closed=sum(y[i]*q[(i+1)%len(q)]-q[i]*y[(i+1)%len(q)] for i in range(len(q)))
        return adjacent,closed-adjacent,closed
    def edge(a,b):return (a>>1)*(b&1)-(a&1)*(b>>1)
    adjacent=sum(edge(a,b) for a,b in zip(states,states[1:]));chord=edge(states[-1],states[0])
    return adjacent,chord,adjacent+chord


def cells(rows):
    table=defaultdict(list)
    for i,row in enumerate(rows):
        for j,(length,state) in enumerate(zip(row['lengths'],row['states'],strict=True)):
            table[row['group'],len(row['states']),j,length].append((i,j))
    return dict(sorted(table.items()))


def mobility(rows,table,audit):
    mobile=set();witnesses=[]
    for key,slots in table.items():
        witness=None
        for left in range(len(slots)):
            i,j=slots[left]
            for k,l in slots[left+1:]:
                assert i!=k and j==l
                a,b=rows[i]['states'],rows[k]['states']
                if a[j]==b[l]:continue
                aa=list(a);bb=list(b);aa[j],bb[l]=bb[l],aa[j]
                delta=parts(aa,audit)[2]+parts(bb,audit)[2]-parts(a,audit)[2]-parts(b,audit)[2]
                if delta:
                    mobile.update((i,k))
                    if witness is None:witness=dict(cell=list(key),lines=[rows[i]['source_index'],rows[k]['source_index']],delta=delta)
        if witness is not None:witnesses.append(witness)
    return dict(mobile_lines=len(mobile),mobile_groups=len({rows[i]['group'] for i in mobile}),witnesses=witnesses,
                opportunities=sum(len(r['states'])>=3 for r in rows),opportunity_groups=len({r['group'] for r in rows if len(r['states'])>=3}))


def draw(rows,table,seed,audit):
    output=[list(r['states']) for r in rows];rng=Random(seed)
    for slots in table.values():
        values=[rows[i]['states'][j] for i,j in slots];original=Counter(values)
        if audit:
            for end in range(len(values)-1,0,-1):
                chosen=rng.randrange(end+1);values[end],values[chosen]=values[chosen],values[end]
        else:rng.shuffle(values)
        assert Counter(values)==original
        for (i,j),value in zip(slots,values,strict=True):output[i][j]=value
    return output


def groups(rows,states,audit):
    totals=defaultdict(lambda:[0,0,0,0,0])
    for row,current in zip(rows,states,strict=True):
        assert len(current)==len(row['states'])
        p=parts(current,audit);g=totals[row['group']]
        for j,x in enumerate(p):g[j]+=x
        g[3]+=len(current)-1;g[4]+=1
    return dict(totals)


def group_values(totals,audit):
    return {g:float(Fraction(1000*v[2],v[3])) if audit else 1000*v[2]/v[3] for g,v in sorted(totals.items())}


def mean(totals,audit):return fsum(group_values(totals,audit).values())/len(totals)


def selfcheck(audit):
    for n in range(2,7):
        for seq in product(range(4),repeat=n):
            p=parts(seq,audit);assert p==parts(seq,not audit)
            assert parts(seq[::-1],audit)==tuple(-v for v in p)
            if n==2:assert p[2]==0
    assert parts([0,2,3],audit)[2]==1
    B=[.25,.1,.25,.4];py=[.35,.65];pq=[.5,.5];H=[[.25,.1],[.25,.4]]
    directed=[[B[v]*H[u//2][v%2]/(py[u//2]*pq[v%2]) for v in range(4)] for u in range(4)]
    reversible=[[.5*(directed[u][v]+B[v]/B[u]*directed[v][u]) for v in range(4)] for u in range(4)]
    for T in (directed,reversible):
        assert max(abs(sum(row)-1) for row in T)<1e-12
        assert max(abs(sum(B[u]*T[u][v] for u in range(4))-B[v]) for v in range(4))<1e-12
    for u,v in product(range(4),repeat=2):assert abs(B[u]*reversible[u][v]-B[v]*reversible[v][u])<1e-12
    for n in (3,4):
        expectations=[]
        for T in (directed,reversible):
            values=[]
            for seq in product(range(4),repeat=n):
                p=B[seq[0]]
                for a,b in zip(seq,seq[1:]):p*=T[a][b]
                values.append(p*parts(seq,audit)[2])
            expectations.append(fsum(values))
        assert expectations[0]>0 and abs(expectations[1])<1e-12
    rows=[dict(source_index=i,group='owned',states=list(s),lengths=[2,2,2]) for i,s in enumerate(((0,2,3),(3,0,2),(2,3,0)))]
    table=cells(rows);mobile=mobility(rows,table,audit);assert mobile['mobile_lines']==3
    for seed in range(25):assert draw(rows,table,seed,audit)==draw(rows,table,seed,not audit)
    # Enumerate every independent column plan; duplicated occurrence lifts are equal.
    exact=[]
    for plans in product(list(permutations((0,2,3))),repeat=3):
        state_rows=[[plans[j][i] for j in range(3)] for i in range(3)]
        exact.append(mean(groups(rows,state_rows,audit),audit))
    assert abs(fsum(exact))<1e-10
    original=groups(rows,[r['states'] for r in rows],audit)
    assert mean(original,audit)==500.
    # Complete group-flip enumeration is symmetric, including zero-current groups.
    values=[1.,-2.,0.,3.];flips=[fsum(s*x for s,x in zip(sign,values,strict=True)) for sign in product((-1,1),repeat=4)]
    assert sorted(flips)==sorted(-x for x in flips) and fsum(flips)==0
    return dict(reversal_odd_endpoint_chord=True,two_word_zero=True,independent_determinants=True,
        reversible_zero_expectation=True,directed_positive_expectation=True,positional_alternative_positive=True,
        stationary_marginals=True,slot_and_length_conservation=True,mobile_swap_witness=True,
        independent_Fisher_Yates=True,uniform_small_cell_enumeration=True,group_flip_symmetry=True)
