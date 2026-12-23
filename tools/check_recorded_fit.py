"""Invented unit checks only. Never read real text or real scores."""
import sys,math,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import recorded_fit as m
from recorded_fit import np
import recorded_audit as audit
from recorded_run import OnlyIT,src

def close(x,y):assert np.allclose(x,y,rtol=0,atol=1e-9)

def extraction():
    assert src.PLAIN.pattern=='['+m.ABC+']+'
    a,x,y=m.features(['ca','bb','ac'],.5)
    close(a[:15],[.5,.25,6,2,2,0,3]+[0]*8)
    close(a[15:18],[2,2,2])
    close(a[15+m.K:17+m.K],[1,1])
    close(a[-m.K:][:2],[1,1])
    close(x,-y)
    assert np.count_nonzero(x)==4
    for words in [['x','cc','z'],['aac','cba','ddd','f','cc','f'],['aa','aa','aa'],['y'*20,'z','ab']]:
        base,real,place=m.features(words,0)
        for t,X in enumerate((real,place)):
            n=len(words)-1
            for i,u in enumerate(m.ABC):
                for j,v in enumerate(m.ABC):
                    count=sum(words[k][-1]==u and words[(k+t)%n+1][0]==v for k in range(n))
                    exp=sum(w[-1]==u for w in words[:-1])*sum(w[0]==v for w in words[1:])/n
                    close(X[i*m.K+j],(count-exp)/math.sqrt(n))
        if words[0]=='aa':close(real,0);close(place,0)
    class Dummy:
        def execute(self,*args):raise AssertionError
    assert not list(OnlyIT(Dummy()).execute(src.SQL,('ZL',)))
    try:OnlyIT(Dummy()).execute(src.SQL,('bad',))
    except ValueError:pass
    else:raise AssertionError

def math_checks():
    h=np.array([0,0,1,2,2,2,2,3])
    f=np.array([-3,2,1,4,-1,3,3,-5.],float)
    y=np.array([1.,0,1,0,1,0,1,1])
    w=m.weights(h)
    close(w,[.125,.125,.25,.0625,.0625,.0625,.0625,.25])
    for p in m.PEN:
        lo,hi=-20.,20.
        for _ in range(100):
            t=(lo+hi)/2
            if p*t+sum(x*(1/(1+math.exp(-x*t))-b)*v for x,b,v in zip(f,y,w))>0:hi=t
            else:lo=t
        coef,g,_=m.fit(f[:,None],y,w,p)
        close(coef,[lo])
        assert g<1e-8
    X=np.stack((f,f**2,np.sin(f)),axis=1)
    p=.01
    beta=m.fit(X,y,w,p)[0]
    def direct(u):
        loss=0
        for j in set(h):
            b=[]
            for row,t in zip(X[h==j],y[h==j]):
                s=sum(r*c for r,c in zip(row,u))
                b.append(math.log(1+math.exp((1-2*t)*s)))
            loss+=sum(b)/len(b)/len(set(h))
        return loss+p*sum(v*v for v in u)/2
    for e in np.eye(len(beta))*1e-5:assert abs(direct(beta+e)-direct(beta-e))<1.e-12
    base=np.array([[0,1],[0,2],[10,2.]])
    a,b=m.prepare([base,base],1,np.array([0,1]),np.array([2]),np.array([.4,.6]))
    close(a,[[1/math.sqrt(2.8),1],[2/math.sqrt(2.8),2]])
    close(b,[[2/math.sqrt(2.8),2]])
    # If all variation is in assessment, blank fitted design and larger penalty on ties.
    data=([np.zeros((10,k)) for k in (3,4,4)],np.arange(10),np.arange(10)%5,np.arange(10)%2)
    z,t=m.predict(data)
    close(z,0)
    assert all(row['penalty']==1 for fold in t for row in fold)
    close(m.metrics(data[1],data[-1],z)[2],[1,1,1,.5,.5,.5,0,0])

def isolation():
    # Separate engineering seed outside frozen control range.
    start=time.monotonic()
    data=m.invented(0,999)
    X,h,f,y=data
    out,z=m.evaluate(data)
    audit.check([(k,l,*r) for k,l,r in zip(h,y,z)],out,False)
    j,r,proof=m.outer(data,3)
    close(z[j],r)
    flip=y.copy()
    flip[j]=1-y[j]
    _,u,other=m.outer((X,h,f,flip),3)
    close(r,u)
    assert proof==other
    alter=[a.copy() for a in X]
    for a in alter:a[j[0]]=99
    _,u,other=m.outer((alter,h,f,y),3)
    close(r[1:],u[1:])
    assert proof==other
    _,u,other=m.outer(([-v for v in X],h,f,1-y),3)
    close(r,-u)
    close(1/(1+np.exp(-r))+1/(1+np.exp(-u)),1)
    print('synthetic isolation and reversal pass',len(y),'pairs in',round(time.monotonic()-start,2),'seconds')

if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
    extraction()
    math_checks()
    isolation()
