import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sp_base import *
from random import Random
def verify(G,X,key,K,y=None):
    T=G['T'];E=G['E']
    H=defaultdict(list);cells=defaultdict(list)
    for i,t in enumerate(T):cells[str(t['cell'])].append(i)
    for i,j in E:
        assert T[i]['cell']==T[j]['cell'] and not T[i]['role'] and T[j]['role']
        H[T[i]['c']].append((i,j))
    def val(i,j):
        n,k=X[i];m,l=X[j]
        return (F(k,n)-F(l,m))*2/(F(1,n)+F(1,m))
    v={k:mean(val(*e) for e in L) for k,L in H.items()};z=mean(v.values())
    assert z==F(K['effect'])
    # Update only affected center means after deleting all incident edges.
    alters=defaultdict(F);vanish=Counter()
    for k,L in H.items():
        remove=defaultdict(list)
        for i,j in L:
            for tag in ('h','q','c'):
                for t in {T[i][tag],T[j][tag]}:remove[tag+str(t)].append(val(i,j))
        for a,r in remove.items():
            alters[a]-=v[k]
            if len(r)==len(L):vanish[a]+=1
            else:alters[a]+=(len(L)*v[k]-sum(r))/(len(L)-len(r))
    D0={a:str((z*len(H)+b)/(len(H)-vanish[a])) for a,b in alters.items()}
    assert D0==K['drop']
    h=tie=0;re=[];ch=[]
    base=float(z)
    for d in range(K['n']):
        r=rng('AD',key,d);I={}
        for cell in cells.values():
            out=cell.copy();r.shuffle(out);I.update(zip(cell,out))
        U=[X[I[i]] for i in range(len(T))]
        re.append(sum(i!=j for i,j in I.items()));ch.append(sum(b!=c for b,c in zip(X,U)))
        def delta(i,j):
            a,b=U[i];c,f=U[j]
            return (b/a-f/c)*2/(1/a+1/c)
        e=mean(mean(delta(i,j) for i,j in cell) for cell in H.values())-base
        if abs(e)<1e-10:
            X,U=U,X;e=mean(mean(val(i,j) for i,j in cell) for cell in H.values())-z;X=U
        h+=e>0;tie+=e==0
    assert h==K['higher'] and tie==K['ties']
    assert [[min(a),mean(a),max(a)] for a in (re,ch)]==[K['permuted'],K['changed']]
    L=z
    if y:
        C=defaultdict(F);size=lost=0
        for i,t in enumerate(T):
            for side,p in enumerate(y[i]):
                size+=len(p)
                for b,f in enumerate(p):
                    if f<0:lost+=len(p)-b;break
        for k,cell in H.items():
            for i,j in cell:
                a,b=X[i][0],X[j][0];factor=F(2*a*b,(a+b)*len(H)*len(cell))
                for l,sign in [(i,1),(j,-1)]:
                    t=T[l]
                    for u,row in enumerate(y[l]):
                        for d,x in enumerate(row):
                            if x!=-1:continue
                            pos=t['lr'][0]-1-d if not u else t['size']-len(row)+d
                            C[t['a'],pos]+=sign*factor/X[l][0]
        L=z+sum(x for x in C.values() if x<0)
        lo,hi=L,z+sum(x for x in C.values() if x>0)
    g=[2*z>=1,min(map(F,D0.values()))>0,(h+tie+1)/(K['n']+1)<=.05,L>0]
    assert g==K['gates'] and all(g)==K['hit']
    if y:return lo,hi,len(C),size-lost
def controls():
    check('lockA');V=get('graph');summary={};passed=True;files=[]
    for tag in ('null','sheet','strong'):
        R=[]
        for k in range(40):
            name='simA'+tag+str(k);Z=get(name);files.append(name)
            for w,G in V.items():
                r=rng('A',w,tag,k)
                S={h:r.choice([15,35]) for h in sorted(set(t['h'] for t in G['T']))}
                X=[]
                for t in G['T']:
                    n=t['N']
                    if tag=='strong':
                        m=max(0,math.floor(n*.25+.5)-2*t['role']);r.sample(range(n),m)
                    else:m=sum(r.randrange(100)<(S[t['h']] if tag=='sheet' else 25) for i in range(n))
                    X.append((n,m))
                verify(G,X,(w,tag,k),Z[w])
            R.append(Z)
        summary[tag]={}
        for w0 in [*W,'joint']:
            w1=W if w0=='joint' else [w0]
            n=sum(all(z[w]['hit'] for w in w1) for z in R)
            summary[tag][w0]=dict(n=n,interval=wilson(n),fails=[sum(any(not z[w]['gates'][i] for w in w1) for z in R) for i in range(4)])
            passed &= n>=32 if tag=='strong' else n<=2
    print(summary,passed)
    put('calA',dict(summary=summary,passed=passed))
    put('auditA',{str((D/(name+'.json')).relative_to(s.ROOT)):hashlib.sha256((D/(name+'.json')).read_bytes()).hexdigest() for name in files+['calA']})
def result():
    check('lockA','auditA');Y=get('valuesA');Z=get('resultA')
    for w,G in get('graph').items():
        X=[(len(a+b),(a+b).count(1)) for a,b in Y[w]]
        b=verify(G,X,w,Z[w]['main'],Y[w]);L=Z[w]['interval']
        assert b==(F(L['lower']),F(L['upper']),L['uncertain'],L['retained'])
        assert sum(len(x) for x in G['components'].values())>=3
        print(w,'verified')
if __name__=='__main__':
    safe();{'controls':controls,'result':result}[sys.argv[1]]()
