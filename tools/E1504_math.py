"""Exact endpoint/word-bag/length-given reversal-current reference."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations,permutations,product
from math import fsum
from random import Random
from tools import E1499_math as current


def body_pools(row):
    pools=defaultdict(list)
    for i in range(1,len(row['states'])-1):pools[row['lengths'][i]].append(i)
    return dict(sorted(pools.items()))


def parts(states,flags,audit):return current.parts([flags[i] for i in states],audit)


def expected(row,flags,audit):
    pools=body_pools(row);states=row['states'];n=len(states)
    key=lambda i:('edge',i) if i in (0,n-1) else ('body',row['lengths'][i])
    if audit:
        positions={key(i):[i] if i in (0,n-1) else pools[row['lengths'][i]] for i in range(n)}
        terms=[]
        for i in range(n-1):
            a,b=key(i),key(i+1);values=[]
            for j in positions[a]:
                for k in positions[b]:
                    if a==b and j==k:continue
                    x,y=flags[states[j]],flags[states[k]]
                    values.append((x//2)*(y%2)-(x%2)*(y//2))
            terms.append(Fraction(sum(values),len(values)))
        adjacent=sum(terms,Fraction())
    else:
        means={}
        for i in range(n):
            k=key(i)
            if k in means:continue
            positions=[i] if i in (0,n-1) else pools[row['lengths'][i]]
            means[k]=(Fraction(sum(flags[states[j]]%2 for j in positions),len(positions)),Fraction(sum(flags[states[j]]//2 for j in positions),len(positions)))
        adjacent=Fraction()
        for i in range(n-1):
            a,b=key(i),key(i+1)
            if a==b:continue
            qa,ya=means[a];qb,yb=means[b];adjacent+=ya*qb-qa*yb
    chord=parts(states,flags,audit)[1]
    return adjacent,Fraction(chord),adjacent+chord


def draw(rows,seed,audit):
    rng=Random(seed);output=[]
    for row in rows:
        states=list(row['states'])
        for positions in body_pools(row).values():
            values=[row['states'][i] for i in positions]
            if audit:
                for end in range(len(values)-1,0,-1):
                    chosen=rng.randrange(end+1);values[end],values[chosen]=values[chosen],values[end]
            else:rng.shuffle(values)
            for i,w in zip(positions,values,strict=True):states[i]=w
            assert Counter(values)==Counter(row['states'][i] for i in positions)
        assert states[0]==row['states'][0] and states[-1]==row['states'][-1] and Counter(states)==Counter(row['states'])
        output.append(states)
    return output


def groups(rows,states,flags,audit):
    gs=defaultdict(lambda:[0]*5)
    for row,ws in zip(rows,states,strict=True):
        ps=parts(ws,flags,audit);g=gs[row['group']]
        for j,x in enumerate(ps):g[j]+=x
        g[3]+=len(ws)-1;g[4]+=1
    return dict(gs)


def support(rows,flags,audit):
    mobile=set();witnesses=[];opportunities=[]
    for row in rows:
        pools=body_pools(row)
        if len(row['states'])>=4 and any(len(xs)>=2 for xs in pools.values()):opportunities.append(row)
        original=None
        for length,positions in pools.items():
            for i,j in combinations(positions,2):
                a,b=row['states'][i],row['states'][j]
                if flags[a]==flags[b]:continue
                if original is None:original=parts(row['states'],flags,audit)[2]
                changed=list(row['states']);changed[i],changed[j]=changed[j],changed[i]
                delta=parts(changed,flags,audit)[2]-original
                if delta:
                    mobile.add(row['source_index']);witnesses.append(dict(source_index=row['source_index'],length=length,positions=[i,j],delta=delta));break
    return dict(opportunities=len(opportunities),opportunity_groups=len({r['group'] for r in opportunities}),mobile_lines=len(mobile),mobile_groups=len({r['group'] for r in rows if r['source_index'] in mobile}),witnesses=witnesses)


def selfcheck(audit):
    cases=0
    for n in range(2,6):
        for flag_values in product(range(4),repeat=n):
            for alternating in (False,True):
                row=dict(source_index=0,group='owned',states=list(range(n)),lengths=[2+(i%2 if alternating else 0) for i in range(n)])
                expct=expected(row,flag_values,audit);assert expct==expected(row,flag_values,not audit)
                pools=body_pools(row);plans=[list(permutations(positions)) for positions in pools.values()];values=[]
                for assignment in product(*plans):
                    states=list(row['states'])
                    for positions,plan in zip(pools.values(),assignment,strict=True):
                        for to,source in zip(positions,plan,strict=True):states[to]=row['states'][source]
                    values.append(parts(states,flag_values,audit)[2])
                assert Fraction(sum(values),len(values))==expct[2]
                p=parts(row['states'],flag_values,audit)
                assert p[2]-expct[2]==p[0]-expct[0] and Fraction(p[1])==expct[1]
                if n<=3:assert expct[2]==p[2]
                cases+=1
    row=dict(source_index=0,group='owned',states=[0,1,2,3],lengths=[2]*4);flags=[0,2,3,0]
    certificate=support([row],flags,audit);assert certificate['mobile_lines']==1
    for seed in range(25):
        a=draw([row],seed,audit);assert a==draw([row],seed,not audit)
        assert a[0][0]==0 and a[0][-1]==3 and Counter(a[0])==Counter(row['states'])
    duplicate=Counter(tuple(p) for p in permutations((0,0,1)));assert len(set(duplicate.values()))==1
    return dict(exhaustive_cases=cases,exact_expected_current=True,without_replacement_antisymmetry=True,
        independent_labelled_pairs=True,fixed_chord_cancels=True,two_three_word_zero_residual=True,
        fixed_endpoints_and_word_bags=True,complete_length_vector_given=True,mobile_swap_witness=True,
        independent_permutation_replay=True,duplicate_lift_uniform=True)
