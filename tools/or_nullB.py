"""Rebuild false calls on the frozen controls without the vectorized scorer."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from or_checkB import *
def checknull(w,R,i,Z):
    J=cases(R,'B');U=sorted({v for a in J for v in window(a)})
    def stream(*v):return random.Random(int.from_bytes(hashlib.sha256(repr(('ordered22','B',i,*v)).encode()).digest(),'big'))
    Y={}
    for a in U:
        r=stream(a)
        x=[r.choice([3,5]) for _ in R[a]['L']]
        Y[a]={j:x[j] for j in R[a]['I']}
    assert len({tuple(stream(a).getstate()[1]) for a in U})==len(U)
    H=Counter(R[a]['h'] for a in J)
    g=stream(w,'null','disrupt')
    for j,z in enumerate([Z['exact']]+Z['draws']):
        X={}
        for a,L in Y.items():
            v=list(L.values())
            if j:g.shuffle(v)
            X[a]=dict(zip(L,v))
        total=sum(direct([[X[t][m] for m in I] for t in window(a)])/H[R[a]['h']] for a,I in J.items())
        assert total/len(H)==F(z)
if __name__=='__main__':
    safe();guard('scope','lockB','intake')
    for w,R in read('roster').items():
        J=cases(R,'B');H=Counter(R[a]['h'] for a in J)
        e={a:F(48,25*(len(run)-1)**2) for run in runs(R,'B') for a in run}
        print(w,'expected drift',float(sum(e[a]/H[R[a]['h']] for a in J)/len(H)))
        for i in range(20):
            Z=read('B'+str(i))['null'][w]
            if Z['ok']:checknull(w,R,i,Z);print(w,i,Z['rank'])
