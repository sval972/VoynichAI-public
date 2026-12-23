"""Read-only local closure checks. No corpus access or forecast fitting."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mo_capacity import check_pack
from mo_A import gate,edges,flatten
from mo_B_audit import calibration,validate
from mo_outputs import *
def close():
    safe()
    for t in ['scopeA','scopeB','lockA','lockB','preA','preB']:check(t)
    assert get('auditAreal')['ok'] and get('auditAcal')['ok']
    assert get('gateA')==gate({w:get('calA'+w) for w in W})
    assert get('gateB')==calibration()
    for w in W:
        M=get('maskA')[w];E=edges(M);S=flatten(M);V=get('capacity')[w]
        check_pack(E,V['site']);check_pack([(S[i]['row'],S[j]['row']) for i,j in E],V['opening'])
        R=get('maskB')[w];T=get('outB'+w);validate(T,199)
        Z=get('auditB'+w)
        def loss(p,y):
            return (-math.log1p(math.exp(-p)) if y else -math.log1p(math.exp(p)))/math.log(2)
        gains={}
        for mode in ['all','outside']:
            s=T[mode+'_pred'];H=defaultdict(list)
            for i,r in enumerate(R):
                if mode=='outside' and q(r['h'])=='q20':continue
                g=[loss(s['added'][i],y)-loss(s['base'][i],y) for y in (0,1)]
                if mode=='all':gains[i]=g
                if r['y']!=None:H[r['h']].append(g[r['y']])
            assert abs(sum(sum(v)/len(v) for v in H.values())/len(H)-T[mode])<1e-11
        for k,(n,lo,hi) in Z['bounds'].items():
            H=defaultdict(list)
            for i,r in enumerate(R):
                y=r['y']
                if y!=None:v=[gains[i][y]]*2
                elif k=='all' or (k=='page')==(r['why']=='last_indexed'):v=sorted(gains[i])
                else:continue
                H[r['h']].append(v)
            assert n==sum(map(len,H.values()))
            for j,x in enumerate([lo,hi]):
                assert abs(x-sum(sum(v[j] for v in a)/len(a) for a in H.values())/len(H))<1e-11
    assert render()==(D/'extent.md').read_text(encoding='utf8')
    print('Closure receipts, matching witnesses, gates, log gains and missingness bounds verified')
if __name__=='__main__':close()
