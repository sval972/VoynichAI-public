"""Recount gates directly from each receipt, independent of call flags."""
import sys,math
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ap_frame as f
def gates(t):
    check=[min(map(F,t['exact']))>=F(1,20),all(x>0 for p in t['omit'].values() for x in p),
           all(sum(x<0 for x in d['cmp'])*20>=19*len(d['values']) for d in t['swap'])]
    assert check==t['gates'] and all(check)==t['call']
    return check
def check():
    cal=f.get('calibration')
    decisions=[]
    for i in range(5):
        C=[f.get('c%d_%02d'%(i,j))['views'] for j in range(40)]
        V=cal['summary'][i]
        ok=True
        for tag in ['IT','ZL','joint']:
            sets=[f.W if tag=='joint' else (tag,)][0]
            Fails=[set() for _ in range(3)]
            for j,c in enumerate(C):
                for w in sets:
                    for k,z in enumerate(gates(c[w])):
                        if not z:Fails[k].add(j)
            n=40-len(set.union(*Fails))
            assert n==V[tag]['hits'][0] and list(map(len,Fails))==V[tag]['fails']
            assert V[tag]['cell_positive']==sum(all(c[w]['cell']>0 for w in sets) for c in C)
            for x in V[tag]['hits'][1:]:
                assert abs((n-40*x)**2-40*x*(1-x)*1.95996398454**2)<1e-8
            ok &= n>=32 if i==4 else n<=2
        decisions.append(ok)
    assert decisions==cal['criteria'] and all(decisions[i] for i in [0,1,2,4])==cal['qualified']
    print(decisions)
if __name__=='__main__':
    f.safe();f.check('lock');check()
