import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sp_base import *
import sp_law as law
def edges(G,E):
    return group(E,lambda e:G['T'][e[0]]['c'])
def calc(G,E,fn):
    return mean(mean(fn(*e) for e in es) for es in edges(G,E).values()) if E else None
def stat(G,E,X):
    return calc(G,E,lambda i,j:F(2*(X[i][1]*X[j][0]-X[j][1]*X[i][0]),X[i][0]+X[j][0]))
def omit(G,X):
    T=G['T'];E=G['E'];d={}
    for k in ('c','q','h'):
        for a in sorted({t[k] for t in T}):
            z=stat(G,[(i,j) for i,j in E if a not in (T[i][k],T[j][k])],X)
            d[k+str(a)]=str(z)
    return d
def counts(G,Y):
    return [(t['N'],sum(x==1 for side in v for x in side)) for t,v in zip(G['T'],Y,strict=True)]
def bound(G,Y):
    E=edges(G,G['E']);T=G['T'];weights=defaultdict(F)
    for K in E.values():
        for i,j in K:
            a,b=T[i]['N'],T[j]['N']
            weights[i]+=F(2*b,(a+b)*len(K)*len(E));weights[j]-=F(2*a,(a+b)*len(K)*len(E))
    C=defaultdict(F);base=F();lost=0;seen={}
    for i,(t,v) in enumerate(zip(T,Y,strict=True)):
        for keys,side in zip(mark(t),v,strict=True):
            for k,x in zip(keys,side,strict=True):
                site=(t['a'],k)
                assert seen.setdefault(site,x)==x and x in (-1,0,1)
                if x<0:C[site]+=weights[i]
                else:base+=x*weights[i]
            if -1 in side:lost+=len(side)-side.index(-1)
    N=sum(t['N'] for t in T)
    assert base==stat(G,G['E'],counts(G,Y))
    L=base+sum(min(x,0) for x in C.values());H=base+sum(max(x,0) for x in C.values())
    for sign,total in [(-1,L),(1,H)]:
        X=[(t['N'],sum(v==1 or (v<0 and C[t['a'],k]*sign>0)
             for ks,s0 in zip(mark(t),y) for k,v in zip(ks,s0))) for t,y in zip(T,Y)]
        assert stat(G,G['E'],X)==total
    return dict(lower=str(L),upper=str(H),uncertain=len(C),retained=N-lost,positions=N,unique=len(seen))
def panel(G,w,tag,k):
    r=rng('A',w,tag,k)
    sheet={h:r.choice([15,35]) for h in sorted({t['h'] for t in G['T']})}
    Y=[]
    for t in G['T']:
        n=t['N']
        if tag=='strong':
            K=set(r.sample(range(n),max(0,(n+2)//4-2*t['role'])))
            v=[int(i in K) for i in range(n)]
        else:v=[int(r.randrange(100)<(25 if tag=='null' else sheet[t['h']])) for _ in range(n)]
        l=t['lr'][0]-1;Y.append([v[:l],v[l:]])
    return Y
def run(G,X,key,num,lower=None):
    T=G['T'];E=G['E'];z=stat(G,E,X)
    cell=group(range(len(T)),lambda i:tuple(T[i]['cell']))
    move=[v for v in cell.values() if len(v)>1]
    assert sum(map(len,move))==len(T)
    U=edges(G,E);A=math.lcm(*map(len,U.values()))
    B=math.lcm(*range(2,1+2*max(t['N'] for t in T)))
    F0=[(i,j,A//len(v)) for v in U.values() for i,j in v]
    def total(V):
        x=0
        for i,j,m in F0:
            a,b=V[i];c,d=V[j]
            x+=(b*c-d*a)*(B//(a+c))*m
        return x
    t=total(X);assert F(2*t,A*B*len(U))==z
    hi=tie=0;ch=[];repl=[]
    for ix in range(num):
        r=rng('AD',key,ix);V=X[:];n=0
        for a in move:
            b=a[:];r.shuffle(b)
            for i,j in zip(a,b):V[i]=X[j];n+=i!=j
        c=total(V);hi+=c>t;tie+=c==t
        ch.append(sum(u!=v for u,v in zip(X,V)));repl.append(n)
    D0=omit(G,X)
    g=[z>=F(1,2),all(F(v)>0 for v in D0.values()),20*(1+hi+tie)<=num+1,(z if lower is None else lower)>0]
    summary=lambda a:[min(a),mean(a),max(a)]
    return dict(effect=str(z),drop=D0,higher=hi,ties=tie,changed=summary(ch),permuted=summary(repl),n=num,gates=g,hit=all(g))
def extras(G,Y):
    T=G['T'];E=G['E'];X=counts(G,Y)
    unique={}
    for i,j in E:unique.setdefault(tuple(sorted((T[i]['a'],T[j]['a']))),[i,j])
    M=o.graph.packing(sorted(unique));o.graph.check_pack(sorted(unique),M)
    dis=[unique[tuple(e)] for e in M['matching']]
    sub=dict(disjoint=dis,strict=[e for e in E if all(T[i]['strict'] for i in e)],
             off20=[e for e in E if all(T[i]['q']!='q20' for i in e)],
             common=[e for e,f in zip(E,G['common']) if f],other=[e for e,f in zip(E,G['common']) if not f])
    S={k:[len(L),len(edges(G,L)),str(stat(G,L,X))] for k,L in sub.items()}
    part=[]
    for side in (0,1):
        V=[(t['N'],v[side].count(1)) for t,v in zip(T,Y)]
        part.append(stat(G,E,V))
    assert sum(part)==stat(G,E,X)
    def regions(L):
        l=[e for e in L if all(T[i]['N']>8 for i in e)]
        def rates(i):
            n,k=X[i];a=sum(side[:4].count(1) for side in Y[i])
            return F(a,8),F(k-a,n-8)
        res=[calc(G,l,lambda i,j:rates(i)[k]-rates(j)[k]) for k in (0,1)]
        return dict(n=len(l),near=float(res[0]),far=float(res[1]),delta=float(res[0]-res[1]))
    joint=regions(dis);K=edges(G,[e for e in dis if all(X[i][0]>8 for i in e)])
    v=sum(law.var(8,X[i][0]-8,X[i][1])/(len(K)*len(es))**2 for es in K.values() for e in es for i in e)
    joint['sd']=math.sqrt(v)
    return dict(subsets=S,parts=list(map(float,part)),regions=regions(E),conditional=joint,matched=dis)
def testA():
    law.test()
    T=[dict(a=a,c=c,lr=[5,5],N=8,size=12) for a,c in zip('abba',[1,1,2,2])]
    T[3].update(lr=[5,6],N=9,size=13)
    G=dict(T=T,E=[[0,1],[2,3]])
    assert mark(T[0])==[[4,3,2,1],[8,9,10,11]]
    def fixture(x,y):
        return [[[x,0,0,0],[0]*(t['N']-4)] if t['a']=='a' else [[y,1,0,0],[0]*4] for t in T]
    z=bound(G,fixture(-1,-1))
    vals=[stat(G,G['E'],counts(G,fixture(x,y))) for x,y in itertools.product([0,1],repeat=2)]
    assert (min(vals),max(vals))==(F(z['lower']),F(z['upper']))
    assert len(set(vals))>1
def sim():
    check('lockA');V=get('graph')
    for tag in ['null','sheet','strong']:
        for k in range(40):
            name='simA'+tag+str(k)
            if (D/(name+'.json')).exists():continue
            put(name,{w:run(G,counts(G,panel(G,w,tag,k)),(w,tag,k),39) for w,G in V.items()})
        print(tag,[sum(all(get('simA'+tag+str(k))[w]['hit'] for w in ww) for k in range(40)) for ww in [('IT',),('ZL',),W]],flush=True)
def native():
    check('lockA','auditA');V=get('graph')
    start('A');Y=A(True);put('valuesA',Y);out={}
    for w,G in V.items():
        L=bound(G,Y[w]);z=run(G,counts(G,Y[w]),w,999,F(L['lower']))
        out[w]=dict(main=z,interval=L,details=extras(G,Y[w]))
    put('resultA',out)
if __name__=='__main__':
    safe();testA()
    {'test':lambda:None,'sim':sim,'once':native}[sys.argv[1]]()
