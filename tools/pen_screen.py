"""Post-tuning practice only. No evaluation books."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pen_books import *
from collections import Counter
def data(p):
    with np.load(p,allow_pickle=False) as a:return tuple(a[k] for k in 'XYAQ' if k in a)
def run():
    audit.dpcheck();audit.strips();judge.tests()
    A={h:{} for h in ('A','B')};K=[]
    for i in range(3):
        assert done('tune',i)
        p,t,*_=paths('tune',i);X,Y,P,Q=data(p);T=read(t)
        msg=packet((X,Y,P,Q))
        x=reader(msg);K.append(sha(x));a=json.loads(x)
        if not i:
            original=T
            for T in (T[::-1],[{}]*32):assert reader(msg)==x
            T=original
            assert packet((X,Y,np.flip(np.flip(P,2),2),Q))==msg
            b=json.loads(reader(packet((X,Y,P[::-1],Q[::-1]))))
            for v in b.values():v['data'].reverse()
            assert enc(b)==x
            m=json.loads(reader(packet((X,Y,P[:,:,::-1],Q[:,::-1]))))
            for h,v in m.items():A[h]['mirror']=Counter(u['primary'][0] for u in v['data'])
        e=judge.grade(P,Q,T,a)
        for h,v in e.items():
            A[h][str(i)]={k:[t['result'] for t in w['pages']] for k,w in v.items()}
    put(R/'screen.json',enc([K,A]))
    for h,a in A.items():
        print(h,a['mirror'],{k:sum(t=='ok' if k not in ('wrong','duplicate','absent') else t=='false' for j in range(3) for t in a[str(j)][k]) for k in a['0']})
if __name__=='__main__':run()
