"""Exact finite controls for an all-parameter boundary-only repetition bound."""
from fractions import Fraction as F
from itertools import product
from math import comb,prod

def parts(B,flags):
    assert len(B)==len(flags) and all(p>0 for p in B) and sum(B)==1
    a=sum(p*(s>>1) for p,s in zip(B,flags,strict=True));b=sum(p*(s&1) for p,s in zip(B,flags,strict=True));assert 0<a<1 and 0<b<1
    c=sum(p*(s>>1)*(s&1) for p,s in zip(B,flags,strict=True))-a*b;R0=sum(p*p for p in B);H=sum(p*p*((s>>1)-a)*((s&1)-b) for p,s in zip(B,flags,strict=True));L=min(1/(a*(1-b)),1/((1-a)*b))
    return dict(a=a,b=b,c=c,R0=R0,H=H,L=L)

def fn(N,x):return sum((N-d)*x**(d-1) for d in range(1,N))

def upper(N,p):
    assert N>=2;x=max(F(),min(F(1),p['L']*p['c']));return min(F(1),p['R0']+p['L']*max(p['H'],F())*fn(N,x)/comb(N,2))

def kernel(B,flags,lam):
    p=parts(B,flags);assert 0<=lam<=p['L'];a,b=p['a'],p['b'];return [[B[j]*(1+lam*((flags[i]>>1)-a)*((flags[j]&1)-b)) for j in range(len(B))] for i in range(len(B))]

def multiply(A,B):return [[sum(a*b for a,b in zip(row,column,strict=True)) for column in zip(*B)] for row in A]

def exact_repeat(B,K,N):
    total=F()
    for ids in product(range(len(B)),repeat=N):
        probability=B[ids[0]]*prod(K[i][j] for i,j in zip(ids,ids[1:]));repeats=sum(ids[i]==ids[j] for i in range(N) for j in range(i+1,N));total+=probability*repeats
    return total/comb(N,2)

def selfcheck():
    flags=[0,1,2,3,0,1,2,3];raws=[[4,1,1,4,2,1,1,2],[1,4,4,1,1,2,2,1],[1]*8];checks=powerchecks=tailchecks=0;signs=set()
    for raw in raws:
        B=[F(x,sum(raw)) for x in raw];p=parts(B,flags);a,b,c=p['a'],p['b'],p['c'];signs.add((c>0)-(c<0));assert a*(1-a)*b*(1-b)-c*c>=0
        for fraction in (F(),F(1,4),F(1,2),F(3,4),F(1)):
            lam=fraction*p['L'];K=kernel(B,flags,lam);assert all(min(row)>=0 and sum(row)==1 for row in K);assert all(sum(B[i]*K[i][j] for i in range(len(B)))==B[j] for j in range(len(B)));assert abs(lam*c)<=1
            matrices=[];A=K
            for d in range(1,8):
                matrices.append(A)
                for i,j in product(range(len(B)),repeat=2):
                    predicted=B[j]*(1+lam*(lam*c)**(d-1)*((flags[i]>>1)-a)*((flags[j]&1)-b));assert A[i][j]==predicted;powerchecks+=1
                actual=sum(B[i]*A[i][i] for i in range(len(B)));assert actual==p['R0']+lam*(lam*c)**(d-1)*p['H'];A=multiply(A,K)
            signed=sum(B[i]*K[i][j]*((flags[i]>>1)*(flags[j]&1)-(flags[i]&1)*(flags[j]>>1)) for i,j in product(range(len(B)),repeat=2));assert signed==lam*(a*(1-a)*b*(1-b)-c*c)
            for N in range(2,9):
                actual=sum((N-d)*sum(B[i]*matrices[d-1][i][i] for i in range(len(B))) for d in range(1,N))/comb(N,2);formula=p['R0']+lam*fn(N,lam*c)*p['H']/comb(N,2);assert actual==formula and actual<=upper(N,p);checks+=1
                if N<=4:assert exact_repeat(B,K,N)==formula;tailchecks+=len(B)**N
    assert signs=={-1,0,1}
    # These exact points catch sign/index errors. The continuum inequality is
    # justified by the decreasing alternating-series argument in the protocol.
    for N in range(2,65):
        for k in range(-16,17):
            x=F(k,16);assert fn(N,x)>0
            if x<=0:assert fn(N,x)<=N-1
            else:assert fn(N,x)<=comb(N,2)
    B=[F(1,8)]*8;p=parts(B,flags);copy=[[F(3,4)*int(i==j)+F(1,4)*B[j] for j in range(8)] for i in range(8)];repeat=exact_repeat(B,copy,3);assert repeat>upper(3,p) and all(sum(B[i]*copy[i][j] for i in range(8))==B[j] for j in range(8))
    # A common prior preserves the per-component upper bound without assuming
    # independent classes/lines in the observed manuscript.
    Bs=[[F(x,sum(raw)) for x in raw] for raw in raws[:2]];lam=[parts(B,flags)['L']/2 for B in Bs];actual=sum(pi*exact_repeat(B,kernel(B,flags,l),3) for pi,B,l in zip((F(2,5),F(3,5)),Bs,lam,strict=True));cap=sum(pi*upper(3,parts(B,flags)) for pi,B in zip((F(2,5),F(3,5)),Bs,strict=True));assert actual<=cap
    try:parts([F(1,2)]*2,[0,0])
    except AssertionError:pass
    else:raise AssertionError('degenerate flags admitted')
    return dict(source_reads=0,exact_matrix_power_entries=powerchecks,exact_tail_sequences=tailchecks,repeat_formulas_and_bounds=checks,positive_negative_zero_withinword_covariance=True,boundary_zero_entries_allowed=True,stationarity_normalization=True,rank_one_power_identity=True,current_identity=True,duplicate_flag_wordIDs=True,mixture_bound=True,word_identity_memory_exceeds_bound=True,degenerate_flag_refusal=True,continuum_proof='Analytic alternating-series/positive-polynomial inequality; finite controls are not a continuum search')

if __name__=='__main__':
    import json
    print(json.dumps(selfcheck()))
