import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sp_base import *
from sp_cover import saved
def project(w,d):
    # The object hook discards length, offset, marker rank and all other row attributes.
    def filterrow(x):
        if 'p' in x:return (x['p'],x['n'],x['zone'][0],x['h'],x['label'],x.get('ready'),x.get('T'))
        return x
    def read(k,hook):
        buf=saved('reports/drawing_edge/'+k+'.json','reports/drawing_edge/lock.json')
        return json.loads(buf,object_hook=hook)[w]
    mask=read('mask',filterrow);log=read('exposure',None)
    out={};P={};counts=Counter()
    for p,n,h,l,_,_,tag in log:
        assert (p,n) not in out and d[p][1:3]==(l,h)
        out[p,n]=(tag,None,h,l);counts[tag]+=1
    bank=Counter(t[3] for t in mask['R'])
    for p,n,k,h,l,ready,eligible in mask['G']:
        assert out[p,n]==('gap',None,h,l) and k in ('P0','P1') and eligible==(ready and bank[h]>=2)
        z='T' if eligible else 'no_bank' if ready else 'not_ready'
        out[p,n]=(z,k,h,l);counts[z]+=1
    assert counts['gap']==len(mask['G'])
    assert counts['T']==dict(IT=178,ZL=109)[w]
    return out,counts
def flow(A,B):
    K={k for k,v in A.items() if v[0]=='T'}
    def tag(k):
        if k not in B:return 'missing'
        a,b=A[k],B[k]
        assert a[2:]==b[2:]
        if b[1] is not None and a[1]!=b[1]:return 'different_class'
        return b[0]
    c=Counter(map(tag,K));assert sum(c.values())==len(K)
    return c
def data():
    _,d=s.scope()
    a,x=project('IT',d);b,y=project('ZL',d)
    u,v=flow(a,b),flow(b,a)
    common=set((k,t) for k,t in a.items() if t[0]=='T')&set(b.items())
    assert len(common)==u['T']==v['T']
    S=Counter(t[2] for k,t in common)
    Q=Counter(q(t[2]) for k,t in common)
    z=dict(total=[x,y],loss=[u,v],common=len(common),sizes=sorted(S.values()),gatherings=sorted(Q.values()),split=Counter(t[3] for k,t in common),
           missing=[len(set(a)-set(b)),len(set(b)-set(a))],faces=len({k[0] for k,t in common}))
    print(z);put('location',z)
def fixture():
    A={(1,1):('T','P0','H','L'),(2,1):('T','P1','H','L')}
    B={(1,1):('T','P1','H','L')}
    assert flow(A,B)=={'different_class':1,'missing':1}
if __name__=='__main__':
    safe();fixture();data()
