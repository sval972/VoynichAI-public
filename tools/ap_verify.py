"""Independent folded differences via residuals at both endpoints and squared lengths."""
import sys,math,random,hashlib,itertools,statistics
from collections import Counter,defaultdict
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ap_frame as f
def draw(case,*args):
    data=repr(('E2430',)+tuple(case)+args).encode()
    return random.Random(int(hashlib.sha256(data).hexdigest(),16))
def rows(R,case,side):
    C=defaultdict(lambda:defaultdict(list))
    for r in R:
        for j in range(r['cuts']):
            v='E' if not j else 'G' if j-1==r['rank'] else 'I'
            l=r['L'][j];h=r['h']
            if case is None:a=f.ABC.index(r['A'][j])
            else:
                role=('E','I','M','IE'[l%2],'X')[case[0]] if v=='G' else v
                base=dict(E=[60,15,10,15],I=[15,60,10,15],M=[37.5,37.5,10,15],X=[10,10,65,15])[role]
                block=draw(case,'sheet',h).choice(range(4))
                urn=[a for a,b in enumerate(base) for _ in range(int(b*.8)+20*(a==block))]
                assert len(urn)==100
                a=draw(case,'site',(r['p'],r['n'],r['zone'][0]),j).choice(urn)
            C[h,l,r['p'] if side else ''][v].append(a)
    cap={k:min(map(len,d.values())) for k,d in C.items() if len(d)==3}
    H=sorted(set(k[0] for k in cap));n=25 if case is None else 5
    S={};V={}
    for h in H:
        den=sum(m for k,m in cap.items() if k[0]==h)
        S[h]=[[F(0)]*n for _ in range(3)]
        for k,m in cap.items():
            if h!=k[0]:continue
            T=[]
            for i,role in enumerate('EGI'):
                t=C[k][role]
                a=[F(t.count(j)*m,len(t)*den) for j in range(n)]
                T.append(a)
                for j,x in enumerate(a):S[h][i][j]+=x
            V[k]=T
    return S,V
def scale(S):
    D=math.lcm(*(x.denominator for a in S.values() for r in a for x in r))
    return D,{h:[[int(v*D) for v in r] for r in a] for h,a in S.items()}
def group(S):
    G={}
    for h,(e,g,i) in S.items():
        q=h.partition('-')[0]
        a,b=G.setdefault(q,([0]*len(e),[0]*len(e)))
        for j,x in enumerate(g):
            a[j]+=x-e[j];b[j]+=x-i[j]
    return list(G),list(G.values())
def projection(a,b):
    # y is residual from I, x from E. Use the cosine rule.
    xx=sum(x*x for x in a);yy=sum(x*x for x in b);xy=sum(x*y for x,y in zip(a,b))
    if xx<=xy:v=a
    elif yy<=xy:v=b
    else:v=[(yy-xy)*x+(xx-xy)*y for x,y in zip(a,b)]
    mn=min(v);d=max(v)-mn
    return ([x-mn for x in v],d) if d else ([1]*len(v),2)
def fit(B,D):
    Q,G=group(B)
    U={};lo=[F(0),F(0)]
    for q,t in zip(Q,G):
        train=[x for b,x in zip(Q,G) if b!=q]
        v,d=projection(*[[sum(y) for y in zip(*rows)] for rows in zip(*train)])
        U[q]=[F(x,d) for x in v]
        for i in range(2):lo[i]+=sum(x*y for x,y in zip(t[i],U[q]))/(len(B)*D)
    return U,lo
def disrupt(B,D,ref,i,order,t):
    Q,G=group(B)
    M=[G[Q.index(q)] for q in order]
    def flip(a,b):
        return ([-x for x in a],[y-x for x,y in zip(a,b)]) if not i else ([x-y for x,y in zip(a,b)],[-y for y in b])
    alt=[flip(*x) for x in M]
    size=len(B)*D
    assert len(t['cmp'])==len(t['values'])==2**len(Q)
    hits=0
    for idx,flags in enumerate(itertools.product([False,True],repeat=len(Q))):
        arr=[(y if z else x) for x,y,z in zip(M,alt,reversed(flags))]
        a,b=[[sum(z) for z in zip(*r)] for r in zip(*arr)]
        terms=[]
        for x,y in arr:
            v,d=projection([u-p for u,p in zip(a,x)],[u-p for u,p in zip(b,y)])
            terms.append((sum(j*k for j,k in zip(v,(x,y)[i])),d))
        den=math.prod(d for _,d in terms)
        num=sum(n*(den//d) for n,d in terms)
        test=num*ref.denominator-ref.numerator*den*size
        hits+=test>=0
        assert (test>0)-(test<0)==t['cmp'][idx] and num/(den*size)==t['values'][idx]
    assert hits==t['inclusive'] and t['ties']==t['cmp'].count(0)
    return hits*20<=2**len(Q)
def verify(R,rec,case=None,side=False):
    S,V=rows(R,case,side);D,B=scale(S)
    U,g=fit(B,D);N=len(B)
    assert list(map(str,g))==rec['exact'] and list(map(float,g))==rec['gaps']
    assert U=={q:[F(x,d) for x in a] for q,(a,d) in rec['fold'].items()}
    totals=[F(0)]*3;cell=F(0)
    for (h,*_),T in V.items():
        v=U[f.q(h)]
        x=[sum(y*z for y,z in zip(v,t))/N for t in T]
        totals=[a+b for a,b in zip(totals,x)]
        cell+=x[1]-max(x[0],x[2])
    assert list(map(float,totals))==rec['val'] and float(cell)==rec['cell']
    ok=True
    assert set(rec['omit'])==set(S)|set(U)
    for k in rec['omit']:
        _,z=fit({h:v for h,v in B.items() if h!=k and not h.startswith(k+'-')},D)
        assert list(map(float,z))==rec['omit'][k]
        ok &= min(z)>0
    assert sorted(rec['blocks'])==sorted(U)
    results=[disrupt(B,D,g[i],i,rec['blocks'],t) for i,t in enumerate(rec['swap'])]
    assert rec['gates']==[min(g)*20>=1,ok,all(results)] and rec['call']==all(rec['gates'])
def interval(k):
    p=k/40;z=1.95996398454
    return [k,*[(p+z*z/80+s*z*math.sqrt(p*(1-p)/40+z*z/6400))/(1+z*z/40) for s in [-1,1]]]
def batch(i):
    f.check('lock')
    B=f.get('masked');cases=[]
    for j in range(40):
        case=f.get('c%d_%02d'%(i,j))
        assert case['case']==[i,j]
        V=case['views']
        for w in f.W:verify(B[w],V[w],(i,j))
        cases.append(V)
    summary={}
    for tag in (*f.W,'joint'):
        col=lambda v:[v[tag]] if tag!='joint' else list(v.values())
        summary[tag]=dict(hits=interval(sum(all(t['call'] for t in col(v)) for v in cases)),
           fails=[sum(not all(t['gates'][k] for t in col(v)) for v in cases) for k in range(3)],
           cell_positive=sum(min(t['cell'] for t in col(v))>0 for v in cases),
           mean_cell=statistics.mean(min(t['cell'] for t in col(v)) for v in cases))
    f.put('verified%d'%i,summary)
    print(i,[s['hits'][0] for s in summary.values()],flush=True)
def report():
    a=[f.get('verified%d'%i) for i in range(5)]
    ok=[all(t['hits'][0]>=32 if i==4 else t['hits'][0]<=2 for t in v.values()) for i,v in enumerate(a)]
    f.put('calibration',dict(audit=True,summary=a,criteria=ok,qualified=all(ok[:3]+ok[4:])))
def test():
    import ap_compare as p
    f.test()
    assert p.score([[5,2,3],[2,2,6],[2,5,3]])[0][:2]==[0,0]
    assert projection([-3,0,3],[0,-3,3])[0][:2]==[0,0]
    assert p.score([[3,0],[2,1],[1,2]])==([1,1],2)
    R=[dict(h='q%d-%d'%(i//2,i),n=i,p='a',zone=['P0'],cuts=4,rank=1,L=[1]*5,A=list(a))
       for i,a in enumerate(['axbax','byzay','yxabb','aaaaa','bxybb','abbya'])]
    for z in range(5):verify(R,p.run(R,(z,2)),(z,2))
    t=p.run(R);verify(R,t)
    # Direct exact refits from unaggregated rows for every tiny assignment.
    for r in (0,2):
        v=t['swap'][r//2]['values']
        for i,target in enumerate(v):
            vals=[]
            for row in R:
                held=f.q(row['h'])
                def vec(x):
                    a=x['A']
                    T=[[F(a[0]==k),F(a[2]==k),F((a[1]==k)+(a[3]==k),2)] for k in f.ABC]
                    if i>>t['blocks'].index(f.q(x['h']))&1:
                        for l in T:l[1],l[r]=l[r],l[1]
                    return T
                X=[vec(x) for x in R if f.q(x['h'])!=held]
                M=[[statistics.mean(v) for v in zip(*letters)] for letters in zip(*X)]
                b=sum((g-u)*(e-u) for e,g,u in M)
                d=sum((e-u)**2 for e,g,u in M)
                y=max(0,min(1,b/d)) if d else 0
                s=[g-u-y*(e-u) for e,g,u in M]
                vals.append(sum((x[1]-x[r])*(z-min(s))/(max(s)-min(s)) for x,z in zip(vec(row),s)) if max(s)>min(s) else 0)
            assert float(statistics.mean(vals))==target
    C=[dict(x,A=list('xxxxx')) if f.q(x['h'])=='q0' else x for x in R]
    assert p.run(C)['fold']['q0']==t['fold']['q0']
    flat=p.run([dict(x,A=list('aaaaa')) for x in R])
    assert all(v['ties']==8 for v in flat['swap']) and not flat['call']
if __name__=='__main__':
    f.safe()
    if sys.argv[1:]==['test']:test()
    elif sys.argv[1:]==['summary']:report()
    elif sys.argv[1:]==['native']:
        f.check('lock');f.check('cal_lock')
        B=f.read(False);M=f.get('measurement')
        for w in f.W:
            for name in ('main','side'):verify(B[w],M[w][name],side=name=='side')
        f.put('verified_native',{'ok':True})
    elif len(sys.argv)==3 and sys.argv[1]=='batch':batch(int(sys.argv[2]))
    else:raise ValueError
