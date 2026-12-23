import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from opens_mask import *
def admitted(k):
    check('lock'+k,'audit'+k)
    if get('cal'+k)['passed'] is not True:raise RuntimeError('control stop')
    M=mask()
    def projection(ix,d,letters):
        A,L,y=old.frame(ix,d,False)
        assert not y
        return A,L,[]
    A,L,V=old.collect(projection)
    assert A==M and L==old.get('exposureA') and not any(V.values())
    # Compare the entire class-only frame first. Project only authorized fields on a verified new read.
    def release(ix,d,letters):
        a,l,v=projection(ix,d,False)
        w=next(iter(ix.values()))[1].view
        assert a==M[w] and src.encode(l)==src.encode(L[w])
        for t in make(a,k)['T']:
            p,n,c,line,j,width,b=t['key']
            r,x,z=ix[p,n+line];seg=r['segments'][j]
            assert x.zone[0]==c and width==len(seg) and r['boundaries'][j-1:j+1]==['certain','certain']
            if k=='F':
                assert line==0
                v.append(int(seg[b] in 'pf'))
            else:
                assert k=='G'
                f=seg[:b]+'*'+seg[b+1:]
                assert set(f).isdisjoint('pfkt')
                v.append(f)
        return a,l,v
    start('measurement'+k)
    A,L,V=old.collect(release)
    assert A==M and L==old.get('exposureA') and src.encode(roster(M,k))==src.encode(get('mask'+k))
    put('responses'+k,V);return V
def gate(k,tags,n,limit,minimum,audit):
    check('lock'+k)
    ok=True;z={};pins={}
    for t in tags:
        books=[]
        for j in range(n):
            name=k+t+str(j)
            a=get(name);audit(t,j,a)
            pins[name]=hashlib.sha256((D/(name+'.json')).read_bytes()).hexdigest()
            books.append(a)
        z[t]={}
        for w in [*W,'joint']:
            u=W if w=='joint' else [w]
            h=sum(all(a[b]['hit'] for b in u) for a in books)
            z[t][w]=dict(n=h,range=wilson(h,n),fail=[sum(any(not a[b]['gates'][i] for b in u) for a in books) for i in range(len(books[0]['IT']['gates']))],
                avg=[mean(float(F(str(a[b]['main']))) for a in books) for b in u])
            ok &= (h>=minimum if t=='plant' else h<=limit)
        print(t,[x['n'] for x in z[t].values()],flush=True)
    put('cal'+k,dict(passed=ok,book=z))
    pins['cal'+k]=hashlib.sha256((D/('cal'+k+'.json')).read_bytes()).hexdigest()
    put('audit'+k,{str((D/(p+'.json')).relative_to(s.ROOT)):v for p,v in pins.items()})
    print('pass',ok)
