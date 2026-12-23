"""Independent decision arithmetic on receipt columns only, no intake."""
import sys,math
from pathlib import Path
from fractions import Fraction as F
from statistics import mean
from collections import defaultdict,Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
import solo_frame as a
def score(z):
    table=defaultdict(list)
    for d,y in z:table[d.sheet].append(F(1+y,2))
    return mean(mean(t) for t in table.values()) if table else None
def agrees(u,v):assert (u==v==None) or abs(float(u)-float(v))<1e-14
def check(D,P,Y,report):
    assert len(D)==len(P['full'])==len(Y)
    assert set(Y)=={1,-1}
    obs=[(d,y*p[0][0]) for d,y,p in zip(D,Y,P['full']) if p]
    assert report['primary'][:3]==[len(obs),len({d.sheet for d,j in obs}),sum(j==0 for d,j in obs)]
    main=score(obs)
    agrees(main,report['primary'][3])
    z=[(d,0 if not p else y*p[0][0]) for d,y,p in zip(D,Y,P['full'])]
    agrees(score(z),report['diagnostic']['absent_half'][3])
    ranks=0
    for i in range(1,200):
        z=[(d,y*p[0][i]) for d,y,p in zip(D,Y,P['full']) if p]
        ranks+=score(z)<main
        agrees(score(z)-F(1,2),report['disrupt'][i-1])
        assert report['ties'][i-1]==sum(j==0 for d,j in z)
    assert ranks==report['beats']
    survival=True
    for name in ('sheet','gathering','pair','shape'):
        def key(d):
            return dict(sheet=d.sheet,gathering=d.sheet.partition('-')[0],pair=d.pair,shape=(d.pair[1][0],d.pair[1][-1],len(d.pair[1])))[name]
        for g,u in zip(sorted({key(d) for d,l in obs}),report['omissions'][name],strict=True):
            t=score([(d,y) for d,y in obs if key(d)!=g])
            agrees(t,u)
            survival&=t!=None and t>F(1,2)
    reduced=[(d,y) for d,y in zip(D,Y) if not d.sheet.startswith('q20-')]
    z=[(d,y*p[0][0]) for (d,y),p in zip(reduced,P['reduced'],strict=True) if p]
    agrees(score(z),report['reduced'][3])
    passing=main>=F(14,25) and ranks>=190 and survival and len({d.sheet for d,y in z})>=10 and score(z)>F(1,2)
    assert report['passed']==passing
    extrema=iter(report['source']['extrema'])
    for p in P['full']:
        if not p: continue
        votes=list(map(F,p[1].values()))
        assert (sum(votes)>0)-(sum(votes)<0)==p[0][0]
        t=next(extrema)
        if len(votes)==1:assert t==None
        else:
            values=[mean(votes[:j]+votes[j+1:]) for j in range(len(votes))]
            assert [min(values),max(values)]==list(map(F,t))
    assert next(extrema,'end')=='end'
    return passing
def main():
    a.verify(a.load('admission'));a.verify(a.load('lock'));a.verify(a.load('seal'))
    out=a.load('result')
    flag=[]
    for w,plan,y in zip(a.V,a.load('predictions'),a.load('orders'),strict=True):
        B,D,_=a.decode(w)
        flag.append(check(D,plan,y,out[w]))
        print(w,out[w]['primary'],out[w]['checks'])
    assert out['joint']==all(flag)
    print('both views, all disruptions, omissions, sources and refit checked')
if __name__=='__main__':
    if not __debug__:raise RuntimeError
    main()
