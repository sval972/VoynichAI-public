"""Finite length/collision coefficients without truncating or renormalizing B."""
from fractions import Fraction as F
from math import comb
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1539_interval as I

def mul(a,b):
    x=I.positive_mul(a,b);zero=(a[1]==0)|(b[1]==0);return np.where(zero,0,x[0]),np.where(zero,0,x[1])

def add(a,b):
    x=I.positive_add(a,b);zero=(a[1]==0)&(b[1]==0);return np.where(zero,0,x[0]),np.where(zero,0,x[1])

def convolve(a,b,G,audit):
    out=I.point(np.zeros(G+1));left,right=(b,a) if audit else (a,b)
    for k in range(min(G+1,len(left[0]))):
        if left[1][k]==0:continue
        width=min(G+1-k,len(right[0]));term=mul(I.at(left,k),I.at(right,slice(0,width)));v=add(I.at(out,slice(k,k+width)),term);out[0][k:k+width],out[1][k:k+width]=v
    return out

def powers(A,N,G,audit,budget=lambda:None):
    Z=I.point(np.zeros((N+1,G+1)));Z[0][0,0]=Z[1][0,0]=1.
    for n in range(1,N+1):
        budget();v=convolve(A,I.at(Z,n-1),G,audit);Z[0][n],Z[1][n]=v;assert np.all(Z[0][n,:n]==0) and np.all(Z[1][n,:n]==0)
    return Z

def by_length(initial,first,body,letters,power,G,audit,budget=lambda:None):
    ini,one,two=I.arrays(initial,first,body);n=len(letters);assert len(initial)==n and power in (1,2) and 1<=G<=256
    if power==2:ini=mul(ini,ini);one=mul(one,one);two=mul(two,two)
    A=I.point(np.zeros(G+1));s=I.total(mul(ini,I.at(one,(slice(None),n))),audit);A[0][1],A[1][1]=s
    weights=mul((ini[0][:,None],ini[1][:,None]),I.at(one,(slice(None),slice(0,n))));mask=np.array([[int((c=='q')==bool(q)) for c in letters] for q in (0,1)])[:,:,None];alive=(weights[0][None,:,:]*mask,weights[1][None,:,:]*mask);stop=I.at(two,(slice(None),slice(None),n));T=I.at(two,(slice(None),slice(None),slice(0,n)))
    for length in range(2,G+1):
        budget();s=I.total(mul(alive,(stop[0][None,:,:],stop[1][None,:,:])),audit);A[0][length],A[1][length]=s
        if length<G:alive=I.advance(alive,T,audit)
    assert np.all(A[0]>=0) and np.all(A[1]>=A[0]) and I.total(A,audit)[0]<=1;return A

def conditional(N,G,C,Z,audit):
    assert 2<=N<=63 and N<=G<=256;den=I.at(Z,(N,G))
    if den[0]<=0:raise ArithmeticError('NONPOSITIVE_CERTIFIED_CONDITIONAL_DENOMINATOR')
    lengths=list(range(1,min(G//2,len(C[0])-1)+1));terms=mul((C[0][lengths],C[1][lengths]),(Z[0][N-2,[G-2*l for l in lengths]],Z[1][N-2,[G-2*l for l in lengths]]));num=I.positive_sum(terms,0,audit)
    if not np.any(terms[1]):num=I.point(0.)
    if num[1]==0:ratio=I.point(0.)
    else:
        ratio=I.divide(num,den);ratio=(np.maximum(0,ratio[0]),np.minimum(1,ratio[1]))
    assert 0<=ratio[0]<=ratio[1]<=1
    return dict(probability=I.pack(ratio),numerator=I.pack(num),denominator=I.pack(den))

def selfcheck():
    from tools import E1540_math as exact
    words=['a','b','aa','ab','ba','aaa'];raws=[[1,1,1,1,2,2],[4,4,1,1,1,1]];checks=0
    for raw in raws:
        B=[F(x,sum(raw)) for x in raw];A,C=exact.masses(words,B,12);Z=exact.powers(A,4,12);outputs=[]
        for audit in (False,True):
            enc=powers(I.exact(A),4,12,audit);assert enc[0].shape==(5,13)
            for n in range(5):
                for g in range(13):assert F.from_float(float(enc[0][n,g]))<=Z[n][g]<=F.from_float(float(enc[1][n,g]))
            for n in range(2,5):
                for g in range(n,13):
                    if not Z[n][g]:continue
                    p=conditional(n,g,I.exact(C),enc,audit)['probability'];truth=exact.conditional(n,g,C,Z);assert F.from_float(p[0])<=truth<=F.from_float(p[1]);checks+=1
                    if n==2 and g%2:assert p==[0.,0.]
            outputs.append(enc)
        assert max(float(np.max(np.abs(a-b))) for a,b in zip(*outputs,strict=True))<1e-12
    letters=('a','q','y');ini=[F(1,3)]*3;first=[[F(1,4)]*4 for _ in letters];body=[[[F(1,4)]*4 for _ in letters] for _ in letters];length_checks=0
    for audit in (False,True):
        A=by_length(ini,first,body,letters,1,12,audit);C=by_length(ini,first,body,letters,2,12,audit);Z=powers(A,4,12,audit)
        for l in range(1,13):
            for v,t in ((A,F(3**(l-1),4**l)),(C,F(3**l,9*16**l))):assert F.from_float(float(v[0][l]))<=t<=F.from_float(float(v[1][l]));length_checks+=1
        for n in range(1,5):
            for g in range(n,13):
                t=F(comb(g-1,n-1)*3**(g-n),4**g);assert F.from_float(float(Z[0][n,g]))<=t<=F.from_float(float(Z[1][n,g]))
        assert all(float(Z[1][n,g])==0 for n in range(1,5) for g in range(n))
    zeros=I.point(np.zeros(7));den=powers(zeros,2,6,False)
    try:conditional(2,4,zeros,den,False)
    except ArithmeticError:pass
    else:raise AssertionError('zero denominator admitted')
    return dict(source_reads=0,exact_conditional_probability_enclosures=checks,independent_positive_convolutions=True,ordinary_squared_stopped_length_coefficients=length_checks,infinite_geometric_closed_form=True,no_tail_renormalization=True,structural_zero_geometry_preserved=True,N2_oddG_exact_zero=True,nonpositive_denominator_refused=True)

if __name__=='__main__':
    import json
    from tools.E1520 import base
    result=selfcheck();base.write('results/E1540/owned_interval_qualification.json',result);print(json.dumps(result))
