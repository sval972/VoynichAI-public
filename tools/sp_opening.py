import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sp_base import *
import statistics
laws=dict(null=(0,0),diluted=(.35,.10),uniform=(.35,.35),small=(.10,.03))
views=['equal','thinned','independent','copied']
def word(w,i,token):
    return tuple(-1 if j==i else token for j in range(w))
def layout(k):
    r=rng('opening',k);U=[]
    def frame(code):
        w=r.randint(3,6);i=r.randrange(w)
        return word(w,i,(code,r.randrange(32 if code==2 else 128)))
    for h in range(40):
        for opening in range(10):
            A=[[frame(l) for _ in range(r.randint(3,7))] for l in range(2)]
            if r.random()<.32:
                f=frame(2)
                for v in A:
                    i,j=r.sample(range(len(v)),2);v[i]=f
                    if r.random()<.2:v[j]=f
            thin=r.random()>=.56;rank=0
            for l,v in enumerate(A):
                rank+=r.random()<.25
                for f in v:
                    rank+=1;pos=f.index(-1);special=f[(pos+1)%len(f)][0]==2
                    U.append((h,opening,l,rank,f,pos,special,thin,[r.random() for _ in range(6)]))
                rank+=r.random()<.25
    return U
def render(f,i,y):
    a=(f,int(y));lexicon=(a[0][:i]+(a[1],)+a[0][i+1:])
    item=f;variant=tuple(int(y) if x==-1 else x for x in item)
    assert lexicon==variant and a[0]==item
    return lexicon
def tabulate(L):
    H=defaultdict(lambda:[[],[]]);J=defaultdict(lambda:[[],[]])
    for h,o,l,r,f,p,y in L:
        H[h%2,r,len(f),p][l].append((h,o,y))
        J[h,o,f][l].append(y)
    T=defaultdict(list);O=defaultdict(list);M=set();n=m=0
    for a,b in H.values():
        for i,o,x in a:
            for j,u,y in b:
                if i!=j:
                    T[min(i,j),max(i,j)].append(x-y);M.update(((i,o),(j,u)));n+=1
    Q=defaultdict(list)
    for (i,j),v in T.items():
        t=mean(v);Q[i].append(t);Q[j].append(t)
    for (h,o,f),(a,b) in J.items():
        if a and b:
            O[h,o].append(mean(a)-mean(b));m+=len(a)*len(b)
    B=defaultdict(list)
    for (h,o),v in O.items():B[h].append(mean(v))
    stat=lambda R:mean(mean(v) for v in R.values()) if R else None
    return [stat(Q),stat(B),n,m,len(M),len(O),len(Q),len(B)]
def observe(U,law):
    L=[[[],[]] for _ in views]
    for h,o,l,r,f,pos,special,thin,V in U:
        d,e,a,b,c,j=V
        y=d<(.005 if l else .005+law[special])
        x=render(f,pos,y)
        assert x[:pos]+(-1,)+x[pos+1:]==f
        t=h,o,l,r,f,pos,int(y)
        L[0][0].append(t);L[0][1].append(t);L[1][0].append(t)
        if not thin:L[1][1].append(t)
        for z,k in ((2,0),(2,1),(3,0),(3,1)):
            if k and thin:continue
            flip,retain=(e,a) if not k or (z==3 and j<.8) else (b,c)
            Y=y^(flip<.02)
            if retain<(.65 if Y else .97):L[z][k].append((*t[:-1],int(Y)))
    assert L[0][0]==L[0][1]==L[1][0] and L[2][0]==L[3][0]
    return {tag:[tabulate(z) for z in pair] for tag,pair in zip(views,L)}
def stats(A):
    target=[.32775,.33018,.1166,.0891,.21115,.24108]
    valid=[];k=j=0
    for a,b in A:
        if min(a[2:4]+b[2:4])<10 or min(a[6:]+b[6:])<2:continue
        x,y=a[:2];u,v=b[:2];z=[x,u,y,v,x-y,u-v];valid.append(z)
        k+=x>y>0 and u>v>0
        j+=x>=target[0] and u>=target[1] and x-y>=target[4] and u-v>=target[5] and min(y,v)>0
    summary=[]
    for t,U in zip(target,zip(*valid)):
        L=sorted(U);lo=L[int(.025*len(L))];hi=L[-1-int(.025*len(L))]
        summary.append(dict(mean=mean(L),se=statistics.stdev(L)/math.sqrt(len(L)),range=[lo,hi],covers=lo<=t<=hi))
    return dict(books=len(A),invalid=len(A)-len(valid),direction=[k,wilson(k,len(A))],benchmark=[j,wilson(j,len(A))],stats=summary,
                medians=[[statistics.median(z) for z in list(zip(*(p[i] for p in A)))[2:]] for i in [0,1]])
def checkE():
    f=word(3,1,9);g=word(3,1,8)
    # One line-1 site used twice against the same frame on line two. A different sheet supplies rank matches.
    X=[(0,0,0,1,f,1,1),(0,0,1,2,f,1,0),(0,0,1,3,f,1,1),(2,0,0,2,g,1,1),(2,0,1,3,g,1,1)]
    assert tabulate(X)==[1,.25,1,3,2,2,2,2]
    assert tabulate(X[:3])[0] is None
    assert tabulate(X[:2])[1]==1
    # Full-spelling matching, diagnostic only.
    assert tabulate([(h,o,l,r,render(v,p,y),p,y) for h,o,l,r,v,p,y in X])[1]==0
    assert tabulate([X[0],X[2]])[1]==0
    assert tabulate([X[0],X[1]])[1]==1
    # Reverse roles and class while preserving consecutive ranks.
    assert tabulate([(*X[0][:-1],0),(*X[1][:-1],1)])[1]==-1
    assert tabulate([X[0],(*X[1][:4],g,1,0)])[1] is None
    # Published marginal effects alone permit both extremes on disconnected excluded sites.
    for x in (0,1):
        add=[(1,0,0,1,g,1,x),(1,0,1,2,f,1,1-x)]
        assert tabulate(X+add)==tabulate(X) and add[0][-1]-add[1][-1]==2*x-1
    assert min(n for n in range(1,10) if sum(math.comb(n,k)*.9**k*.1**(n-k) for k in range(n//2+1,n+1))>=.95)==3
def run():
    for k in range(100):
        name='opening'+str(k)
        if (D/(name+'.json')).exists():continue
        U=layout(k);put(name,{j:observe(U,v) for j,v in laws.items()})
        if k%20==19:print(k+1,flush=True)
    R=[get('opening'+str(i)) for i in range(100)]
    Z={j:{w:stats([z[j][w] for z in R]) for w in views} for j in laws}
    put('explain',Z)
    for j,U in Z.items():
        for name,v in U.items():
            print(j,name,v['invalid'],v['direction'][0],v['benchmark'][0],*[round(a['mean'],3) for a in v['stats'][:4]],''.join(str(int(a['covers'])) for a in v['stats']))
if __name__=='__main__':
    safe();checkE()
    if sys.argv[1:]==['sim']:run()
    else:assert sys.argv[1:]==['test']
