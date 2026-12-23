"""Fresh refiltering, separate direction denominators and repeated-site checks."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dl_scope import *
def direct(bank):
    C=[]
    for j in (0,1):
        v=Counter();g=Counter();p=Counter();z=Counter();u=Counter()
        for a in bank:
            t,e=a[1-j],a[j];k=(t[0],len(t),t[-1])
            v[e]+=1;g[k]+=1;p[t]+=1;z[k,e]+=1;u[t,e]+=1
        C.append((v,g,p,z,u,len(bank)+len(v)+1))
    def prob(j,t,e):
        v,g,p,z,u,n=C[j];k=(t[0],len(t),t[-1])
        S=F(z[k,e]*n+8*(v[e]+1),n*(g[k]+8))
        return S,(u[t,e]+8*S)/(p[t]+8),int(e not in v)
    return prob
def ratios(f,c,i,ext):
    R=[]
    for j,x in enumerate([c[:i],c[i:]]):
        a,b,t=f(j,x,ext[j]);d,e,y=f(j,c,ext[j])
        R.append((a/d,b/e,y))
    return R
def value(x,y):
    b=[];p=[]
    for j in range(2):
        odds=x[0][j]*x[1][j]/(y[0][j]*y[1][j])
        b.append(math.log2(1+odds));p.append(odds)
    return b[0]-b[1],int(p[1]<1)+.5*int(p[1]==1),b
def index(A):
    L=A['records'];E=A['edges'];D=defaultdict(list)
    for j,(a,b) in enumerate(E):
        assert a!=b and L[a]['cell']==L[b]['cell'] and L[a]['n']==1 and L[b]['n']==2
        D[L[a]['c']].append(j)
    return D
def metrics(A,Y):
    L=A['records'];E=A['edges'];D=index(A)
    G=[math.fsum(Y[i][0] for i in J)/len(J) for J in D.values()]
    return math.fsum(G)/len(G),mean(mean(Y[i][1] for i in J) for J in D.values())
def gradecheck(A,t,vals,limit):
    L=A['records'];E=A['edges'];D=index(A)
    g,c=metrics(A,vals)
    assert abs(g-t['value'])<1e-11 and abs(c-t['credit'])<1e-11
    for h,x in t['omit'].items():
        V=[]
        for T in D.values():
            y=[vals[j][0] for j in T if all(h not in [L[i]['h'],q(L[i]['h'])] for i in E[j])]
            if y:V.append(mean(y))
        assert abs(mean(V)-x)<1e-11
    rank=1+sum(g-d<=1e-12 for d in t['draws'])
    seq=[g>=.01,c>=.55,all(x>0 for x in t['omit'].values()),rank*20<=limit+1]
    assert t['rank']==rank and len(t['draws'])==limit and t['gates']==seq and t['ok']==all(seq)
def independent(w,R,X,A,sites,U,Z):
    E=A['edges'];L=A['records'];ids=defaultdict(list)
    for i,r in enumerate(L):ids[tuple(r['cell'])].append(i)
    ext=[(X[a][1][i-1],X[a][1][i+n]) for a,i,n in sites]
    by=defaultdict(list)
    for i,(a,b) in enumerate(E):by[tuple(sorted((L[a]['h'],L[b]['h'])))].append(i)
    triples=[(R[a]['h'],x,t[i+1]) for a,(_,t) in X.items() for i,x in t.items() if i+1 in t]
    inventory=defaultdict(set)
    for a,(_,V) in X.items():
        for x in V.values():inventory[x].add(R[a]['h'])
    T={};extra=set()
    for hold,J in by.items():
        for outside in [False,True]:
            if outside and any(q(h)=='q20' for h in hold):continue
            permitted={h for h,x,y in triples if h not in hold and (not outside or q(h)!='q20')}
            f=direct([(x,y) for h,x,y in triples if h in permitted])
            for i in J:
                a,b=E[i];k,t,n=sites[b];c=X[sites[a][0]][1][sites[a][1]]
                l,r=X[k][1][t],X[k][1][t+1];assert c==l+r
                if outside:
                    if not all(any(q(h)!='q20' and h not in hold for h in inventory[v]) for v in [c,l,r]):continue
                    extra.add(i)
                    v=value(*(ratios(f,c,len(l),ext[j]) for j in [a,b]))
                    assert abs(v[0]-Z['outside'][i][0])<1e-11
                else:
                    T[i]={j:ratios(f,c,len(l),ext[j]) for j in ids[tuple(L[a]['cell'])]}
    assert set(Z['outside'])==extra
    @lru_cache(None)
    def term(i,a,b):return value(T[i][a],T[i][b])
    vals=[term(i,a,b) for i,(a,b) in enumerate(E)]
    for t,u in zip(vals,Z['offers']):
        assert abs(t[0]-u[0])<1e-11 and t[1]==u[1] and all(abs(p-r)<1e-11 for p,r in zip(t[2],u[2:4]))
    for sheet in (False,True):
        t=Z['result'][str(sheet)];gradecheck(A,t,vals,199)
        cells=defaultdict(list)
        for j,r in enumerate(L):cells[tuple(r['cell']),r['h'] if sheet else ''].append(j)
        r=sd('A',w,-1,'real',sheet)
        for x,mv in zip(t['draws'],t['move'],strict=True):
            perm={}
            for G in cells.values():
                J=G.copy();r.shuffle(J);perm.update(zip(G,J))
            out=[term(i,perm[a],perm[b]) for i,(a,b) in enumerate(E)]
            assert abs(metrics(A,out)[0]-x)<1e-11
            assert mv[:2]==[sum(j!=k for j,k in perm.items()),sum(ext[j]!=ext[k] for j,k in perm.items())]
def controls():
    A=read('offers');Z=read('booksA')
    for arm,Q in Z.items():
        for book in Q:
            for w,t in book.items():
                C=[4 if b else .25 for b in t['cue']]
                v=[(math.log2(2*C[b]/(C[a]+C[b])),int(C[b]>C[a])+.5*int(C[a]==C[b])) for a,b in A[w]['edges']]
                gradecheck(A[w],t,v,39)
    assert calibration(Z)==read('gateA')
def test():
    import dl_A as p
    p.fixture()
    b={'a':[('a','e'),('f','e'),('foo','a')],'b':[('e','foo'),('e','foo')],'z':[('z','x')]}
    for deny in [{'a'},{'z'},{'z','b'}]:
        ref=direct([t for h,v in b.items() if h not in deny for t in v]);x=p.train(b)(deny)
        for j,t,e in itertools.product([0,1],['a','e','foo','z','?'],['e','foo','x','!']):
            assert ref(j,t,e)==x(t,e,j)
    # Whole fixture with repeated uses and two physical sheets excluded.
    R={};X={}
    for i in range(7):
        a=str(i);R[a]=dict(stratum=['1','S','B'],label='train',h='q'+str(i)+'-1',rule='strict')
        v=['e xy a','foo x y e','z x y a','e xy z','x y xy','x y xy','foo a e'][i].split()
        X[a]=(v,dict(enumerate(v)))
    A,sites,U=p.prepare(R,X);Z=p.main('invented',R,X,A,sites,U,set())
    independent('invented',R,X,A,sites,U,Z)
if __name__=='__main__':
    safe()
    if sys.argv[1]=='test':test()
    elif sys.argv[1]=='cal':controls();print('Verified cue calibration')
    else:raise ValueError
