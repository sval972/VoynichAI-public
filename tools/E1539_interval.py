"""Outward enclosures for stopped-word flag masses and literal collisions."""
from fractions import Fraction as F
from math import inf,nextafter
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))

def exact(values):
    a=np.asarray(values,dtype=object);lo=np.zeros(a.shape);hi=np.zeros(a.shape)
    for ix in np.ndindex(a.shape):
        r=a[ix];assert isinstance(r,(F,int));r=F(r);v=float(r);assert np.isfinite(v);vr=F.from_float(v)
        lo[ix]=v if vr<=r else nextafter(v,-inf);hi[ix]=v if vr>=r else nextafter(v,inf);assert F.from_float(float(lo[ix]))<=r<=F.from_float(float(hi[ix]))
    return lo,hi

def point(x):return np.array(x,dtype=float,copy=True),np.array(x,dtype=float,copy=True)
def add(a,b):return np.nextafter(a[0]+b[0],-np.inf),np.nextafter(a[1]+b[1],np.inf)
def neg(a):return -a[1],-a[0]
def sub(a,b):return add(a,neg(b))
def mul(a,b):
    xs=np.stack([a[i]*b[j] for i in (0,1) for j in (0,1)]);return np.nextafter(xs.min(axis=0),-np.inf),np.nextafter(xs.max(axis=0),np.inf)
def positive_mul(a,b):
    assert np.all(a[0]>=0) and np.all(b[0]>=0);return np.maximum(0,np.nextafter(a[0]*b[0],-np.inf)),np.nextafter(a[1]*b[1],np.inf)
def positive_add(a,b):
    x=add(a,b);return np.maximum(0,x[0]),x[1]
def divide(a,b):
    assert np.all(b[0]>0);xs=np.stack([a[i]/b[j] for i in (0,1) for j in (0,1)]);return np.nextafter(xs.min(axis=0),-np.inf),np.nextafter(xs.max(axis=0),np.inf)
def at(a,index):return a[0][index],a[1][index]
def pack(a):return [np.asarray(x).tolist() for x in a]

def positive_sum(a,axis,audit):
    lo=np.moveaxis(a[0],axis,0);hi=np.moveaxis(a[1],axis,0)
    if audit:
        value=point(np.zeros(lo.shape[1:]))
        for l,h in zip(lo,hi,strict=True):value=positive_add(value,(l,h))
        return value
    while len(lo)>1:
        n=len(lo)//2;x=positive_add((lo[:2*n:2],hi[:2*n:2]),(lo[1:2*n:2],hi[1:2*n:2]));lo2,hi2=x
        if len(lo)%2:lo2=np.concatenate((lo2,lo[-1:]));hi2=np.concatenate((hi2,hi[-1:]))
        lo,hi=lo2,hi2
    return lo[0],hi[0]

def total(a,audit):return positive_sum((a[0].reshape(-1),a[1].reshape(-1)),0,audit)

def arrays(initial,first,body):
    n=len(initial);assert sum(initial)==1 and len(first)==len(body)==n
    assert all(len(r)==n+1 and sum(r)==1 and min(r)>0 for r in first)
    assert all(len(rs)==n and all(len(r)==n+1 and sum(r)==1 and min(r)>0 for r in rs) for rs in body)
    return exact(initial),exact(first),exact(body)

def advance(alive,T,audit):
    n=T[0].shape[0]
    if not audit:
        product=positive_mul((alive[0][:,:,:,None],alive[1][:,:,:,None]),(T[0][None,:,:,:],T[1][None,:,:,:]));return positive_sum(product,1,False)
    value=point(np.zeros((2,n,n)))
    for a in range(n):
        term=positive_mul((alive[0][:,a,:,None],alive[1][:,a,:,None]),(T[0][a][None,:,:],T[1][a][None,:,:]));value=positive_add(value,term)
    return value

def absorption(initial,first,body,letters,power,audit,budget=lambda:None,cap=512,tolerance=1e-14):
    assert power in (1,2);ini,one,two=arrays(initial,first,body);n=len(letters);assert len(initial)==n and 'q' in letters and 'y' in letters
    if power==2:ini=positive_mul(ini,ini);one=positive_mul(one,one);two=positive_mul(two,two)
    mass=point(np.zeros((2,2)));first_stop=positive_mul(ini,at(one,(slice(None),n)))
    for i,c in enumerate(letters):
        q,y=int(c=='q'),int(c=='y');x=positive_add(at(mass,(q,y)),at(first_stop,i));mass[0][q,y],mass[1][q,y]=x
    weights=positive_mul((ini[0][:,None],ini[1][:,None]),at(one,(slice(None),slice(0,n))));mask=np.array([[int((c=='q')==bool(q)) for c in letters] for q in (0,1)])[:,:,None];alive=(weights[0][None,:,:]*mask,weights[1][None,:,:]*mask)
    stop=at(two,(slice(None),slice(None),n));T=at(two,(slice(None),slice(None),slice(0,n)));history=[]
    for length in range(2,cap+1):
        budget();contribution=positive_mul(alive,(stop[0][None,:,:],stop[1][None,:,:]));last=positive_sum(contribution,1,audit)
        for y in (0,1):
            ids=[j for j,c in enumerate(letters) if int(c=='y')==y];s=positive_sum((last[0][:,ids],last[1][:,ids]),1,audit);new=positive_add(at(mass,(slice(None),y)),s);mass[0][:,y],mass[1][:,y]=new
        alive=advance(alive,T,audit);residual=total(alive,audit);history.append(dict(length=length,residual_upper=float(residual[1])))
        if residual[1]<=tolerance:break
    else:raise ArithmeticError('CERTIFIED_ABSORPTION_LENGTH_CAP')
    absorbed=total(mass,audit);whole=(absorbed[0],np.nextafter(absorbed[1]+residual[1],np.inf));enclosed=(mass[0],np.minimum(1,np.nextafter(mass[1]+residual[1],np.inf)))
    assert np.all(mass[0]>=0) and np.all(enclosed[1]>=enclosed[0])
    if power==1:assert whole[0]<=1<=whole[1]
    return dict(power=power,flag_mass=pack(enclosed),absorbed_flag_mass=pack(mass),total_mass=pack(whole),residual_upper=float(residual[1]),last_length=length,history=history)

def coefficients(one,two,initial,letters,audit):
    P=tuple(np.asarray(x) for x in one['flag_mass']);W=tuple(np.asarray(x) for x in two['flag_mass']);a=positive_sum(at(P,(slice(None),1)),0,audit);ix=[i for i,c in enumerate(letters) if c=='q'];ini=exact(initial);b=positive_sum((ini[0][ix],ini[1][ix]),0,audit);c=sub(at(P,(1,1)),positive_mul(a,b));H=point(0.)
    for q,y in ((q,y) for q in (0,1) for y in (0,1)):H=add(H,mul(mul(at(W,(q,y)),sub(point(y),a)),sub(point(q),b)))
    den1=positive_mul(a,sub(point(1.),b));den2=positive_mul(sub(point(1.),a),b);l1=divide(point(1.),den1);l2=divide(point(1.),den2);L=(np.minimum(l1[0],l2[0]),np.minimum(l1[1],l2[1]));R0=tuple(np.asarray(x) for x in two['total_mass']);return dict(a=pack(a),b=pack(b),c=pack(c),H=pack(H),L=pack(L),R0=pack(R0))

def repeat_upper(N,p):
    assert 2<=N<=63;Lu=float(p['L'][1]);Hu=max(0.,float(p['H'][1]));cu=max(0.,float(p['c'][1]));x=min(1.,float(positive_mul(point(Lu),point(cu))[1]));f=point(1.)
    for k in range(2,N):f=positive_add(point(k),positive_mul(point(x),f))
    increment=divide(positive_mul(positive_mul(point(Lu),point(Hu)),f),point(N*(N-1)//2));value=positive_add(point(float(p['R0'][1])),increment);return min(1.,float(value[1]))

def selfcheck():
    from tools.E1539_math import parts,upper
    independent=point(np.zeros((2,2)));independent[0][0,0]=1;assert independent[1][0,0]==0 and not np.shares_memory(*independent)
    fractions=[F(),F(1),F(1,3),F(2,7),F(1,10**300),F(-2,3)]
    checks=0
    for a in fractions:
        for b in fractions:
            for op,truth in ((add,a+b),(sub,a-b),(mul,a*b)):
                lo,hi=op(exact(a),exact(b));assert F.from_float(float(lo))<=truth<=F.from_float(float(hi));checks+=1
            if b>0:
                lo,hi=divide(exact(a),exact(b));assert F.from_float(float(lo))<=a/b<=F.from_float(float(hi));checks+=1
    letters=('a','q','y');initial=[F(1,3)]*3;first=[[F(1,4)]*4 for _ in letters];body=[[[F(1,4)]*4 for _ in letters] for _ in letters];results=[]
    for audit in (False,True):
        one=absorption(initial,first,body,letters,1,audit);two=absorption(initial,first,body,letters,2,audit);p=coefficients(one,two,initial,letters,audit);assert F.from_float(two['total_mass'][0])<=F(1,39)<=F.from_float(two['total_mass'][1]);assert F.from_float(p['c'][0])<=F(-1,36)<=F.from_float(p['c'][1]);assert max(one['residual_upper'],two['residual_upper'])<=1e-14
        for q,y in ((q,y) for q in (0,1) for y in (0,1)):
            exact1=(F(1,12) if (q,y) in ((0,0),(1,0),(0,1)) else F())+F(3,4)*(F(1,3) if q else F(2,3))*(F(1,3) if y else F(2,3));exact2=(F(1,144) if (q,y) in ((0,0),(1,0),(0,1)) else F())+F(1,208)*(F(1,3) if q else F(2,3))*(F(1,3) if y else F(2,3))
            for result,truth in ((one,exact1),(two,exact2)):assert F.from_float(result['flag_mass'][0][q][y])<=truth<=F.from_float(result['flag_mass'][1][q][y])
        results.append((one,two,p))
    for N in (2,3,4,9,63):assert abs(repeat_upper(N,results[0][2])-repeat_upper(N,results[1][2]))<1e-12
    flags=[0,1,2,3,0,1,2,3]
    for raw in ([4,1,1,4,2,1,1,2],[1,4,4,1,1,2,2,1],[1]*8):
        B=[F(x,sum(raw)) for x in raw];p=parts(B,flags);pi={k:pack(exact(v)) for k,v in p.items()}
        for N in range(2,9):assert F.from_float(repeat_upper(N,pi))>=upper(N,p)
    try:absorption(initial,first,body,letters,1,False,cap=2)
    except ArithmeticError:pass
    else:raise AssertionError('absorptioncap')
    return dict(source_reads=0,exact_fraction_arithmetic_enclosures=checks,interval_endpoints_have_independent_storage=True,independent_tensor_accumulations=True,infinite_geometric_flag_masses=True,infinite_exact_collision_total='1/39',ordinary_collision_tail_bounds=True,no_truncation_renormalization=True,signed_covariance_enclosure=True,upper_bound_all_N_controls=True,length_cap_refused=True)

if __name__=='__main__':
    import json
    from tools.E1520 import base
    result=selfcheck();base.write('results/E1539/owned_interval_qualification.json',result);print(json.dumps(result))
