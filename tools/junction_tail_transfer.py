"""Printed TRAIN constants only. Rational inequalities, no empirical input."""
from fractions import Fraction as F
from math import ceil


def scaled_power(b):
    # 2**b, enclosing only the fractional exponent by positive series.
    m=b//1
    x=b-m
    def exp(z):
        term=total=F(1)
        for i in range(1,29):
            term*=z/i
            total+=term
        return total,total+term*z/29/(1-z/30)
    return 2**m*exp(x*L)[0],2**m*exp(x*H)[1]


def log12(x):
    assert 1<=x<=2
    u=(x-1)/(x+1)
    v=2*sum(u**i/i for i in range(1,44,2))
    return v,v+2*u**45/(45*(1-u*u))


L,H=log12(F(2))
e=F(2,10**6)
rows=[('ZL',420,'42.840705','33.943611','4.52284e-18','1e-23'),
      ('IT',1598,'132.778870','102.495824','4.01473e-47','1e-52')]


def certs():
    fmax=log12(1/L)[1]-1+H
    lower=[]
    for _,_,d,b,_,_ in rows:
        lower.append(ceil((F(d)-F(b)-2*e)*L/fmax))
        assert (F(d)-F(b)+2*e)*H/(1-H)<F(d)-e
    assert lower==[104,352]
    assert (1132-4)//2-lower[0]==460
    out=[]
    for name,slots,d,b,u,delta in rows:
        lo,hi=scaled_power(F(b)+e)
        assert 0<(hi-lo)/lo<F(1,10**21)
        for w in ([slots//2,460] if name=='IT' else [slots//2]):
            scale=(w+1)*(F(u)+F(delta))
            z=scale*hi
            # Conservative upward decimals. Prove each one by raising back.
            caps=[]
            for k in (1,2,3):
                left,right=0,10**15
                while left+1<right:
                    mid=(left+right)//2
                    if F(mid,10**15)**k<z:
                        left=mid
                    else:
                        right=mid
                assert F(left,10**15)**k<scale*lo<=z<=F(right,10**15)**k
                caps.append(right)
            k=2 if name=='ZL' else 6
            assert F(1,100)**(k+1)<scale*lo<=z<F(1,100)**k
            # Critical upper tail including slack. Also report the factor for
            # increasing the printed central value while keeping slack fixed.
            critical=F(1,10000)/(w+1)/hi
            factor=(critical-F(delta))/F(u)
            out.append((name,w,caps,k,critical,factor))
    return out


if __name__=='__main__':
    assert __debug__
    for view,w,c,k,crit,factor in certs():
        print(view,w,'caps times 1e15',*c,'last k',k,
              'critical tail and central factor (approx)',float(crit),float(factor))
