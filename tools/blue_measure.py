"""Source-free measurement and feature logic. Input order is recto then verso."""
from io import BytesIO
import math
from collections import Counter
import blue_kernel as model
from blue_kernel import np
from blue_linear_check import decisions
from blue_rgb import count,independent
from PIL import Image,ImageFile

def image_only(stream):
    assert __debug__ and not ImageFile.LOAD_TRUNCATED_IMAGES
    result=[]
    for data,h in stream:
        with Image.open(BytesIO(data),formats=['JPEG']) as im:
            assert im.size==(360,h) and im.mode=='RGB' and im.bits==8 and im.layers==3
            rgb=np.asarray(im)
            assert rgb.shape==(h,360,3)
            n=count(rgb)
            m=independent(rgb)
            assert m==n and 0<=n<=im.width*im.height==rgb.size//3
            result.append([n,h*360])
    return result

def contrast(result):
    f=np.array([n/d for n,d in result])
    assert len(f)>0 and len(f)%2==0 and np.all((f>=0)&(f<=1))
    y=np.sqrt(f[::2])-np.sqrt(f[1::2])
    expected=[math.sqrt(a/b)-math.sqrt(c/d) for (a,b),(c,d) in zip(result[::2],result[1::2],strict=True)]
    np.testing.assert_allclose(y,expected,atol=1e-14,rtol=0)
    return y

def side(rows):
    # Original slot count, ordered intact (zero-based index, spelling) pairs, interruption count.
    values=[]
    slots=draw=first=last=0
    for n,items,d in rows:
        assert n>=1 and d>=0 and (not items or (n>=3 and not d))
        assert [a for a,x in items]==sorted(set(a for a,x in items))
        slots+=n
        draw+=d
        for i,x in items:
            assert 0<=i<n and x and x.isascii() and x.islower() and x.isalpha()
            first+=i==0
            last+=i==n-1
            values.append(x)
    m=len(values)
    assert m>=10
    return values,[len(rows),m,sum(map(len,values)),draw,m/slots,first/m,(m-first-last)/m,last/m]

def leaf(meta,a,b):
    x,u=side(a)
    y,v=side(b)
    assert set(meta)=={'leaf','quire','hand','variety','split','sheet'}
    return dict(**meta,sides=[x,y],layout=np.subtract(u,v))

def verify_design(rows,y,i,j,z):
    # Independent fit-only features and saddle-point ridge solver with free intercept.
    from collections import defaultdict
    train=[rows[t] for t in i]
    ordered=train+[rows[t] for t in j]
    m=len(i)
    sheets=Counter(r['sheet'] for r in train)
    assert not set(sheets)&{rows[t]['sheet'] for t in j}
    inv=np.array([sheets[r['sheet']] for r in train])
    w=1/inv
    def shift(x):return x-np.average(x[:m],axis=0,weights=w)
    def standard(x):
        d=x[:,np.ptp(x[:m],axis=0)>0]
        if d.shape[1]==0:return d
        d=shift(d)
        return d/np.sqrt(np.average(d[:m]**2,axis=0,weights=w))
    def gram(x):
        d=shift(x[:,np.ptp(x[:m],axis=0)>0])
        if d.shape[1]==0:return np.zeros((len(x),m))
        scale=sum(w[t]*np.dot(d[t],d[t]) for t in range(m))/sum(w)
        return (d@d[:m].T)/scale
    def encoding(r):
        a={(k,r[k]):1 for k in ('quire','hand','variety','split')}
        return [a,[[Counter((v[:1],v[-1:],min(len(v),8)) for v in side),Counter(side)] for side in r['sides']]]
    data=[encoding(r) for r in ordered]
    keys=sorted(set().union(*(r[0] for r in data[:m])))
    cat=np.array([[r[0].get(k,0) for k in keys] for r in data])
    num=standard(np.array([[r['leaf'],*r['layout']] for r in ordered],float))
    K=gram(np.column_stack([cat,num]))
    for channel in (0,1):
        vocab=set().union(*(c[channel] for _,sides in data[:m] for c in sides))
        # Sparse signed differences computed from per-side counts.
        features=[]
        for _,sides in data:
            diff=defaultdict(float)
            for sign,s in zip((1,-1),sides):
                counts=s[channel]
                denom=sum(v for key,v in counts.items() if not channel or key in vocab)
                for key,v in counts.items():
                    if key in vocab:diff[key]+=sign*(math.sqrt(v/denom) if channel else v/denom)
            features.append(diff)
        keys=sorted(vocab)
        K+=gram(np.array([[r.get(key,0) for key in keys] for r in features]))
        mat=np.ones((m+1,m+1))
        mat[:m,:m]=K[:m]+np.diag(inv)
        mat[-1,-1]=0
        sol=np.linalg.solve(mat,np.r_[y[i],0.])
        np.testing.assert_allclose(sol[-1]+K[m:]@sol[:-1],z[:,channel],rtol=0,atol=1e-10)

def score(rows,y):
    assert len(rows)==len(y)==len(set(r['leaf'] for r in rows))
    result=model.run(rows,y,verify_design)
    decisions(rows,y,result)
    for r,skip in [(result['main'],None),(result['quire'],None),*[(v,key) for key,v in result['omit'].items()]]:
        truth=[a for a,b in zip(y,rows) if b['sheet']!=skip]
        for j in (0,1):
            d=Counter('tie' if abs(pred[j])<=1e-12 or b==0 else ('hit' if b*pred[j]>0 else 'miss')
                      for pred,b in zip(r['pred'],truth,strict=True))
            assert d['tie']==r['ties'][j] and d['hit']==r['correct'][j]
    return result
