import sys,itertools,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import attach_fit as a
from attach_fit import np
import line_attachment as c

def main():
    words=['by','abc','xx','acc']
    offer=c.masked(words,2,4)
    assert offer==c.masked(['hx','abc','zy','acc'],2,4)
    x,z=a.design(offer)
    u,v=a.design((offer[0],*offer[:0:-1]))
    assert np.array_equal(x,-u) and np.array_equal(z,-v)
    assert np.isclose(a.sigmoid(x.sum())+a.sigmoid(u.sum()),1.)
    b=x.reshape(len(a.ABC)+1,-1)
    assert b[-1,-3]==1 and b[-1,-2]==-1 and np.isclose(b[-1,-1],-2/3)
    assert np.array_equal(b[-1],b[a.ABC.index('x')]) and np.array_equal(b[-1],-b[a.ABC.index('y')])
    assert abs(b).sum()>0
    logits,active,gain=a.law([offer],2)
    assert np.isclose(logits[0],4/3-3) and active[0] and gain[0]>0
    # univariate bisection and independent gradient
    X=np.array([[1.],[1.],[-2.],[1.]])
    y=np.array([[1.],[1.],[0.],[0.]])
    for p in a.PEN:
        l,r=-10,10
        for _ in range(70):
            t=(l+r)/2
            if sum((1/(1+np.exp(-t*x))-b)*x for x,b in zip(X[:,0],y[:,0]))+p*t<0:l=t
            else:r=t
        theta,g=a.fit(X,y,p)
        assert abs(theta[0,0]-l)<1e-8 and g<=1e-8
    assert np.isfinite(a.bits(1,-1000.)) and np.isfinite(a.bits(0,1000.))
    rng=np.random.default_rng(518)
    f=np.arange(60)%5
    h=np.arange(60)%10
    y=rng.integers(2,size=(60,3)).astype(float)
    X=rng.normal(size=(60,6))
    X[:,0]=f==4
    pred,choices,err=a.fitted(X,y,f,h)
    yy=y.copy()
    yy[f==4]=1-yy[f==4]
    X[f==4,0]=10
    zz,other,_=a.fitted(X,yy,f,h)
    assert choices[4]==other[4] and np.allclose(pred[f==4],zz[f==4])
    X[:,0]=f==4
    theta,_=a.fit(X,y,1)
    for j in range(y.shape[1]):
        score=sum(row*(1/(1+np.exp(-sum(row*theta[:,j])))-b)
                  for row,b in zip(X,y[:,j]))+theta[:,j]
        assert np.max(abs(score))<1.01e-8
    empty=a.fitted(np.zeros_like(X),y,f,h)
    assert not empty[0].any() and all(v['penalty']==[100]*3 for v in empty[1])
    # Direct inner refits and independent loss on each assessment fold.
    for j in range(5):
        for k,p in enumerate(a.PEN):
            losses=[]
            for t in range(5):
                if t==j:continue
                fit=(f!=j)&(f!=t)
                theta,g=a.fit(X[fit],y[fit],p)
                ev=a.bits(y,X@theta)
                losses.extend(ev[h==s].mean(0) for s in set(h[f==t]))
            assert np.allclose(choices[j]['loss'][k],np.mean(losses,0),atol=1e-7)
    print('PASS masking, antisymmetry, control direction, scalar solution, ties, unseen features, label isolation and inner selection')
if __name__=='__main__':
    assert __debug__
    main()
