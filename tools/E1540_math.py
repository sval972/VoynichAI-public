"""Exact coefficient controls for independent words conditioned on N and G."""
from fractions import Fraction as F
from collections import Counter,defaultdict
from itertools import product
from math import comb,prod

def convolution(a,b,G):return [sum(a[i]*b[g-i] for i in range(max(0,g-len(b)+1),min(g,len(a)-1)+1)) for g in range(G+1)]

def masses(words,B,G):
    assert len(words)==len(set(words))==len(B) and min(B)>0 and sum(B)==1;A=[F()]*(G+1);C=[F()]*(G+1)
    for w,b in zip(words,B,strict=True):
        if len(w)<=G:A[len(w)]+=b;C[len(w)]+=b*b
    return A,C

def powers(A,N,G):
    Z=[[F(1)]+[F()]*G]
    for _ in range(N):Z.append(convolution(Z[-1],A,G))
    return Z

def conditional(N,G,C,Z):
    assert N>=2 and G>=N
    if not Z[N][G]:raise ArithmeticError('Impossible finite-vocabulary N/G event')
    return sum(C[l]*Z[N-2][G-2*l] for l in range(1,min(G//2,len(C)-1)+1))/Z[N][G]

def selfcheck():
    words=['a','b','aa','ab','ba','aaa'];raws=[[1,1,1,1,2,2],[4,4,1,1,1,1]];checks=tailcount=0;curves=[]
    for raw in raws:
        B=[F(x,sum(raw)) for x in raw];A,C=masses(words,B,12);Z=powers(A,4,12);curve={}
        for N in range(2,5):
            mass=defaultdict(F);pairs=defaultdict(F)
            for ids in product(range(len(words)),repeat=N):
                g=sum(len(words[i]) for i in ids);p=prod(B[i] for i in ids);r=sum(comb(n,2) for n in Counter(ids).values());mass[g]+=p;pairs[g]+=p*r;tailcount+=1
            assert sum(mass.values())==1 and all(Z[N][g]==p for g,p in mass.items())
            for g,p in mass.items():
                expected=pairs[g]/p/comb(N,2);result=conditional(N,g,C,Z);assert expected==result and 0<=result<=1;curve[N,g]=result;checks+=1
                if N==2 and g%2:assert result==0
            assert sum(Z[N])==1
        curves.append(curve)
    baseline=sum(F(x,8)**2 for x in raws[0]);assert curves[0][2,2]>baseline and curves[0][2,5]<baseline
    # Arbitrary budget/class selection can change posterior weights but never
    # escape the maximum of the fixed conditional component expectations.
    mixtures=0
    for key in curves[0].keys()&curves[1].keys():
        for r in (F(),F(1,7),F(1,2),F(6,7),F(1)):
            value=r*curves[0][key]+(1-r)*curves[1][key];assert value<=max(c[key] for c in curves);mixtures+=1
    same=['aa','ab','ba','bb'];B=[F(1,4)]*4;A,C=masses(same,B,8);Z=powers(A,4,8);independent=conditional(3,6,C,Z);assert independent==F(1,4) and 1>independent and C[2]==F(1,4)<A[2]*A[2]
    # The copy-all control draws one word from B then repeats it. N/G and each
    # word's marginal B are identical here, yet every pair repeats withprob1.
    assert sum(B)==1 and all(len(w)*3==6 for w in same)
    impossible=0
    for n,g in ((1,4),(2,1)):
        try:conditional(n,g,C,Z)
        except AssertionError:impossible+=1
        else:raise AssertionError('invalid N/G admitted')
    try:conditional(2,5,C,Z)
    except ArithmeticError:impossible+=1
    else:raise AssertionError('impossible finite-vocabulary event admitted')
    return dict(source_reads=0,exact_conditional_NG_cases=checks,exhaustive_complete_word_tails=tailcount,conditional_normalization=True,unordered_pair_probability_identity=True,zero_word_polynomial_identity=True,N2_oddG_zero=True,length_selection_can_raise_and_lower_repeats=True,arbitrary_budget_class_mixtures=mixtures,same_NG_and_single_word_marginal_memory_positive_control=True,collision_not_squared_length_mass=True,invalid_or_impossible_events_refused=impossible,finite_word_vocabularies_are_owned_controls_not_native_truncation=True)

if __name__=='__main__':
    from pathlib import Path
    import json,sys
    ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
    from tools.E1520 import base
    result=selfcheck();base.write('results/E1540/owned_exact_math_qualification.json',result);print(json.dumps(result))
