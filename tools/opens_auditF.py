import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from opens_mask import *
from opens_live import gate
import numpy as np
def hashed(*items):
    return int.from_bytes(hashlib.sha256(str(('space22',*items)).encode()).digest(),'big')
def verify(G,Z,w,t,k):
    T=G['T'];E=G['E'];B=defaultdict(list)
    for i,a in enumerate(T):B[(*a['o'],*a['shape'])].append(i)
    if k is None:Y=get('responsesF')[w];key=('real',w)
    else:
        key=(t,k,w);Y=[]
        for i,a in enumerate(T):
            u=B[(*a['o'],*a['shape'])];v=len(u)-1
            p=.33
            if t=='plant' and v:p=.05+.8*(v-u.index(i))/v
            if t in ('opening','shape'):p=[.1,.56][hashed('prop',t,k,a['o'],[] if t=='opening' else a['shape'])&1]
            Y.append(int(hashed('Fsite',k,a['key'])<p*(1<<256)))
    C=defaultdict(lambda:defaultdict(list))
    for i,j in E:C[T[i]['h']][tuple(T[i]['o'])].append((i,j))
    stats={};A={}
    for h,opens in C.items():
        s0=F()
        for a,L in opens.items():
            for i,j in L:
                A[i,j]=F(1,len(C)*len(opens)*len(L))
                s0+=F(Y[i]-Y[j],len(L)*len(opens))
        stats[h]=s0
    z=mean(stats.values())
    assert z==F(Z['main'])
    den=Z['den']
    O={h:mean(x for hh,x in stats.items() if hh!=h and q(hh)!=h) for h in set(C)|set(map(q,C))}
    assert {h:str(v) for h,v in O.items()}==Z['drop']
    r=np.random.default_rng(hashed('Fshuffle',key));ref=np.zeros(999,dtype='int64');var=F()
    for u in B.values():
        if len(u)<2:continue
        levels=[]
        for sub in itertools.combinations(u,sum(Y[i] for i in u)):
            levels.append(sum(A[i,j]*((i in sub)-(j in sub)) for i,j in itertools.combinations(u,2)))
        assert sum(levels)==0
        var+=mean(x*x for x in levels)
        ref+=r.choice([int(a*den) for a in levels],size=999)
    assert var==F(Z['variance']) and Z['ref']==ref.tolist()
    high=sum(x>=z*den for x in Z['ref'])
    g=[z*10>=1,(high+1)/1000<=.05,min(O.values())>0,O['q20']>0]
    assert g==Z['gates'] and all(g)==Z['hit'] and high+1==Z['upper']
    if k is None:
        assert min(map(F,Z['omitOpening']))==min(mean([stats[b] for b in C if b!=h]+([mean(mean(F(Y[i]-Y[j]) for i,j in L) for b,L in C[h].items() if b!=a)] if len(C[h])>1 else [])) for h in C for a in C[h])
        print(w,float(z),Z['upper'],Z['gates'],float(var),[(tag,float(min(x for h,x in O.items() if ('-' in h)==tag))) for tag in (True,False)])
if __name__=='__main__':
    safe();M=get('maskF')
    def audit(t,k,A):
        for w in W:verify(M[w],A[w],w,t,k)
    if sys.argv[1:]==['controls']:gate('F',['iid','opening','shape','plant'],60,3,48,audit)
    else:
        assert sys.argv[1:]==['result'];check('lockF','auditF');audit('real',None,get('resultF'))
