import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from opens_mask import *
from sp_capacity import capacity
def table(M,single,mode):
    V=defaultdict(lambda:[[],[]]);T={}
    for t in M:
        a=old.key(t);T[a]=t
        deg=Counter((s0['line'],s0['seg']) for s0 in t['sites'])
        for v in t['sites']:
            i=v['line']
            if single and deg[i,v['seg']]!=1:continue
            V[t['section'],t['var'],t['d'],v[mode],v['width'],v['offset']][i].append(a)
    E=[(i,j) for X,Y in V.values() for i in X for j in Y]
    H={k:v['h'] for k,v in T.items()}
    Q={q(h) for h in H.values()};D0={t['d'] for t in M}
    def count(drop):
        U=[(i,j) for i,j in E if all(drop not in (q(H[v]),T[v]['d']) for v in (i,j))]
        L=[i for i,j in U if i==j]
        across=[(i,j) for i,j in U if i!=j]
        apart=[e for e in across if H[e[0]]!=H[e[1]]]
        def report(P):
            return [len(P),capacity(P)['maximum'],capacity([(H[i],H[j]) for i,j in P])['maximum']]
        return dict(within=[len(L),len(set(L)),len(set(H[i] for i in L))],across=report(across),apart=report(apart))
    return {t:count(t) for t in ['none',*sorted(Q|D0)]}
def test():
    sites=lambda off:[dict(line=i,rank=i+1,seg=2,width=3,offset=off) for i in [0,1]]
    M=[dict(p=str(i),n=4,kind='P0',section='H',var='A',d='1',h=h,sites=sites(i==3)) for i,h in enumerate(['q1-a','q1-a','q2-a','q3-a'])]
    t=table(M,True,'seg')
    assert t['none']==dict(within=[4,4,3],across=[6,1,1],apart=[4,1,1])
    assert not t['1']['within'][0] and t['q2']['across']==[2,1,1]
    assert not table(M,True,'rank')['none']['across'][0]
def main():
    M=mask();out={}
    for w in W:
        for one in (False,True):
            for mode in ('seg','rank'):
                z=table(M[w],one,mode)
                if mode=='seg' and one:assert z['none']['within'][:2]==get('supportG')[w]['ordinal']
                if mode=='rank':
                    assert z['none']['within'][0]==0
                    if one:assert z['none']['apart'][0]>=[164,65][W.index(w)]
                    else:assert z['none']['apart'][0]==[1533,482][W.index(w)]
                k=w+('single' if one else 'all')+mode
                out[k]=z;print(k,z['none'],flush=True)
    put('independent',out)
if __name__=='__main__':
    safe();test();main()
