"""Invented junctions only. Test complete held-fit audit without an output path."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rf_B_audit import *
def invented():
    R=[];Y=[];C=[]
    for k in [1,3,4,6,20]:
        for h in [1,2]:
            for j in range(1,15):
                v=dict(a=10+j,b=11+j,u=4+j%5,v=4+(j+1)%5,dx=1,dy=1,first=1+j%2,last=3,
                       N=j%5,initial='z' if k==3 else 'x')
                R.append(dict(p='p%d_%d'%(k,h),n=j,kind='P0',section='A',var='B',label='train',
                     h='q%d-%d'%(k,h),d='1' if k==1 or (k==3 and j<8) else '2',values=v))
                Y.append(int(j%3==h%3))
                C.append(min(v['N'],j%3))
    return R,np.array(Y,float),np.array(C)
def bench():
    R,Y,C=invented();N=np.array([r['values']['N'] for r in R])
    for mode in ['outside','hand','main']:
        T=plan(R,Y,mode=='outside',mode=='hand')
        z,ac=prediction(T,N,C,Y,True)
        P=alternative(R,Y,mode)
        assert np.allclose(z,check_coeff(P,Y,C,N,ac),rtol=0,atol=1e-9)
        assert np.allclose(T[1],check_coeff(P,Y,None,N,[t[-1] for t in T[0]]),rtol=0,atol=1e-9)
        if mode=='hand':
            assert all(not set(R[j]['h'] for j in te)&set(R[j]['h'] for j in tr) for tr,te,*_ in P)
        # Deliberately corrupt an intercept. Both the fit check and subsequent comparison must reject.
        ac[0][0]+=.2
        try:check_coeff(P,Y,C,N,ac)
        except AssertionError:pass
        else:raise AssertionError
    t=score(R,Y,C,prepare(R,Y),'invented',(1,1));verify(t,39)
    assert t['movable']>0
    print('Invented ordinary, outside, mixed-hand and disruption checks verified')
if __name__=='__main__':safe();bench()
