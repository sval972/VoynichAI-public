import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sp_base import *
import re
def saved(path,manifest=None):
    a=s.ROOT/path
    assert a.resolve()==a
    buf=a.read_bytes()
    if manifest:assert hashlib.sha256(buf).hexdigest()==json.loads((s.ROOT/manifest).read_bytes())[path]
    return buf
def order():return json.loads(saved('reports/ordered/roster.json','reports/ordered/intake.json'))
def decompose(Z):
    def avg(keys,tag):
        return mean(mean(Z[h][tag]) for h in keys) if keys else None
    H=set(Z);C={h for h in H if Z[h]['c']};U={h for h in H if Z[h]['u']}
    assert C|U==H
    f,c,u=avg(H,'f'),avg(C,'c'),avg(U,'u')
    inside=avg(C,'f')
    mix=mean(mean(Z[h]['c' if h in C else 'u']) for h in H)
    def weights(mode):
        return {h:len(Z[h][mode]) for h in H}
    out=dict(full=f,common=c,unmatched=u,restrict=inside,mixed=mix,diff=f-c,
             supportFirst=[f-inside,inside-c],compositionFirst=[f-mix,mix-c],
             both=[avg(C&U,k) for k in 'fcu'],sheets=[len(h) for h in (H,C,U,C&U)],
             undefined=[len(H-C),len(H-U)],counts={k:weights(k) for k in 'fcu'},
             completion=[c*len(C)/len(H),(c*len(C)+len(H-C))/len(H)])
    assert sum(out['supportFirst'])==sum(out['compositionFirst'])==f-c
    assert f-inside==sum(mean(Z[h]['u'])-inside for h in H-C)/len(H)
    assert f-mix==sum((mean(Z[h]['u'])-mean(Z[h]['c']))*len(Z[h]['u'])/len(Z[h]['f']) for h in C&U)/len(H)
    return out
def test():
    z=decompose(dict(a=dict(c=[F(1)],u=[F(0)],f=[F(1),F(0)]),b=dict(c=[],u=[F(0)],f=[F(0)])))
    assert z['full']<F(1,2)<z['common']
    assert z['diff']==F(-3,4)
    assert F(1,2)>F(1,3) and F(1,2)<F(2,3)
    # Remove an off-diagonal match alternative from a 2x2 table.
    for n in (1,2):
        P=list(itertools.permutations(range(n)))
        assert mean(F(sum(i==j for i,j in enumerate(t)),n) for t in P)==F(1,n)
def main():
    r=order()
    # Strictly project just two flat arrays per edition, skipping all core fields.
    buf=saved('reports/ordered/outC.json')
    arrays=lambda k:[json.loads(t) for t in re.findall(b'"'+k+rb'":(\[[^][]*\])',buf)]
    win,sc=arrays(b'windows'),arrays(b'scores')
    assert list(map(len,win))==list(map(len,sc))==[750,254]
    assert all(len(set(u))==len(u) for u in win)
    both=set.intersection(*map(set,win));assert len(both)==248
    D0={};pages=s.scope()[1]
    for w,L,S in zip(W,win,sc):
        Z=defaultdict(lambda:dict(f=[],c=[],u=[]))
        for a,v in zip(L,S,strict=True):
            assert v in ('1','0','1/2')
            m=r[w][a];assert m['p'] in pages and m['h']==pages[m['p']][2]
            z=Z[m['h']];z['f'].append(F(v));z['c' if a in both else 'u'].append(F(v))
        z=decompose(Z)
        assert [round(10000*z[t]) for t in ('full','common')]==dict(IT=[4706,5683],ZL=[5621,5629])[w]
        if w=='IT':assert round(z['unmatched']*10000)==4405
        D0[w]=z
        print(w,json.dumps({k:v for k,v in z.items() if k!='counts'},default=float))
    put('coverage',json.loads(json.dumps(D0,default=str)))
if __name__=='__main__':
    safe();test();main()
