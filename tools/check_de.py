import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from de_score import *
import de_audit as audit
import de_geometry as geom,de_leaf as leaf
def test():
    A=(X(9,10),X(5,10),X(3,10))
    B=(X(4,10),X(4,10),X(5,10))
    assert classify(A)==classify(avg([A,B]))=='interior' and classify(B)=='weak'
    t=[dict(h='q1-1'),dict(h='q2-1')]
    assert not panel(t,lambda i,e:[A,B][i])['stable']
    assert classify((X(1,20),X(1,30),X(0)))=='edge'
    assert X(7*6+2,80)==X(55,100) and mean([X(6,10),X(2,10)])==X(4,10)
    assert X(3,4)*X(2,5)-X(1,3)*X(2,5)==X(1,6)
    # Each stream uses its own training distribution. A held sheet can have the opposite pattern.
    R=[];T=[];C=[];Y=[]
    for j in range(3):
        for i in range(2):
            r=dict(p=str(j),n=i,zone=['P0',None,'H'],h='q'+str(j)+'-1',cuts=3+2*i,uncertain=0,rank=1,
                   total=9+i,T=True,local=True,label='train')
            def feature(tag):
                return dict(key=list(f.key(r)),v={side:[['a',1]]+[[('a' if k==1 and tag and side=='end' else 'b'),1] for k in range(r['cuts'])] for side in f.F})
            R.append(r);T.append(r);C.append(feature(False));Y.append(feature(True))
    M={w:dict(R=R,G=T) for w in f.W}
    z=controls(M,C,'IT')
    audit.audit(M,C,'IT',z)
    assert z['joint']
    for s in f.F:
        for i in range(2):assert z['counts'][s][i]['correct']==200
    out=target(M,C,Y,'IT',f.F)
    audit.audit(M,C,'IT',out,Y)
    assert out['end']['primary']['main'][0]=='edge' and out['start']['primary']['main'][0]=='interior'
    # Merge both letters into a single recorded symbol.
    d=json.loads(json.dumps(C).replace('"b"','"a"'))
    x=target(M,d,d,'IT',f.F)
    assert x['end']['primary']['main'][0]=='weak'
    alt=d[:2]+C[2:]
    a,b=[fits(R,Z,T,'end')['q0-1'] for Z in (C,alt)]
    assert a[0]==b[0] and all(a[1][k]==b[1][k] for k in ('p','q','train','rating'))
    assert a[1]['held']!=b[1]['held']
    # Only length determines letter. All singletons a, all longer b.
    z={1:X(4,5),2:X(1,5)}
    assert classify((z[1],z[1],z[2]))=='edge' and classify((z[1],z[2],z[2]))=='interior'
    # A shift from 0 to 1/4 paragraph-edge contamination can change the band.
    assert classify((X(8,10),X(5,10),X(2,10)))=='middle'
    assert classify((X(8,10),X(5,10)*X(3,4)+X(1,4),X(2,10)))=='edge'
    # Unequal numbers of cuts. Check integration by enumeration.
    M0={'a':.75,'b':.25}
    alt[1]['v']['end'][3]=['b',1]
    y=expected(alt,'end',M0,[0,1])
    v=quick([quick([probe(alt,'end',0,[i,k,0,1],M0) for k in range(1,R[i]['cuts']-1)]) for i in range(2)])
    audit.close(rates(v),y[0])
    audit.close(rates(quick([probe(alt,'end',1,[0,1,b,c],M0) for b,c in [(0,1),(1,0)]])),y[1])
    t=R[0]|dict(n=1,serial=1,end=False,opening=False,loc='+',left=2)
    u=t|dict(n=2,serial=2,left=3)
    assert geom.connection(t,u)=='inside' and geom.connection(t,u|dict(serial=3))=='gap'
    assert geom.connection(t|dict(end=True),u|dict(opening=True))=='break'
    runs=[[t,u,t|dict(left=5),t|dict(left=6)]]
    assert geom.contrast(runs,'toy')['value']==str(geom.delta([X(k,9) for k in (2,3,5,6)]))
    geom.test();leaf.test()
    print('controls, crossed profiles, omissions, gate arithmetic, alignment and synthetic nuisances passed')
if __name__=='__main__':test()
