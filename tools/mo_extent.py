"""B: independently derive eligibility and structural outcomes before scoring."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mo_scope import *
def features(a,x):
    d=a['boundaries'];n=len(a['segments'])
    return dict(chars=sum(map(len,a['segments'])),segments=n,doubt=d.count('uncertain'),certain=d.count('certain'),
          width=len(a['segments'][0]),loc=x.loc,top=int(x.number==1))
def outcome(ix,p,n):
    for depth in [2,3,4]:
        j=n+depth-1
        z=link(ix,p,j)
        if z=='break':return 0,z,depth
        if z!='inside':
            if z=='missing' and not any(b==p and k>j for b,k in ix):z='last_indexed'
            return None,z,depth
    return 1,'reached',5
def frame(ix,design,letters):
    O,L=base(ix,design);B=[];A=[]
    for u in O:
        p,n=u['p'],u['n'];a,x,_=ix[p,n]
        y,z,k=outcome(ix,p,n)
        B.append(dict(u,**features(a,x),y=y,why=z,depth=k))
        if letters:
            v=a['segments'][0][0];assert v in ABC
            A.append(v)
    return B,L,A
def verify(M,L):
    # Audit all openings from structural exposure alone. No use of feature values.
    for w in W:
        table={(a[0],a[1]):a for a in L[w]}
        def join(a):
            b=table.get((a[0],a[1]+1))
            if b is None or b[8]!=a[8]+1 or not a[13] or not b[13] or b[12] not in ('+','*') or a[5]!=b[5] or a[11]!=b[10]:return None
            return int(a[11])
        Y={}
        for k,a in table.items():
            if not a[10] or a[11] or a[9] not in ('strict','spacing') or a[4] not in list('12345') or a[5][2] in (None,'','?','@') or a[5][-1] not in ('A','B') or join(a)!=0:continue
            j=1
            while j<=3:
                v=join(table[k[0],k[1]+j])
                if v!=0:break
                j+=1
            Y[k]=1 if j==4 else 0 if v else None
        assert len(M[w])==len(Y) and Y=={(u['p'],u['n']):u['y'] for u in M[w]}
def counts(M):
    out={}
    for w,R in M.items():
        Y=[x for x in R if x['y']!=None]
        H={v['h'] for v in Y}
        def pair(T):return [sum(x['y']==j for x in T) for j in [0,1]]
        mixed=sum(all(pair([x for x in Y if x['h']==h])) for h in H)
        for V in (Y,[x for x in Y if q(x['h'])!='q20']):
            for b in {q(x['h']) for x in V}:assert all(pair([x for x in V if q(x['h'])!=b]))
        out[w]=dict(all=pair(Y),sheets=len(H),mixed=mixed,out=pair([x for x in Y if q(x['h'])!='q20']),
             prev=pair([x for x in Y if x['prev']]),loss=Counter(x['why']+str(x['depth']) for x in R if x['y']==None),
             split={s0:Counter(str(x['y']) for x in R if x['label']==s0) for s0 in ('train','validation')},
             depth=Counter(str(u['depth']) for u in Y))
    A,B=[{key(x):x['y'] for x in M[w]} for w in W]
    out['joint']=Counter(str(A[k])+'/'+str(B[k]) for k in A.keys()&B.keys())
    return out
def testB():
    from dataclasses import replace
    ix,P=test()
    R=frame(ix,P,True)
    assert [x['y'] for x in R[0]]==[0,None]
    j=('f2r',2);a,x,z=ix[j]
    for word in ('f','aaa'):
        b=dict(a,segments=[word]*9)
        assert frame(ix|{j:(b,x,'short')},P,True)[::2]==R[::2]
    assert outcome(ix|{j:(a,replace(x,end=True),z)},'f2r',1)==(None,'orphan',2)
    assert outcome(ix|{j:(a,replace(x,end=True),z),('f2r',3):(a,replace(x,number=3,serial=3,opening=True),z)},'f2r',1)[0]==0
    Z=ix|{('f2r',k):(dict(a,locus_id='f2r.'+str(k)),replace(x,number=k,serial=k),z) for k in range(2,6)}
    assert outcome(Z,'f2r',1)[0]==1
    assert frame(Z,P,True)[0][0]['chars']==R[0][0]['chars']
if __name__=='__main__':
    safe();testB()
    if sys.argv[1]=='count':
        check('scopeB');start('countB')
        M,L,A=collect(frame);verify(M,L);v=counts(M)
        assert not any(A.values())
        print(v);put('exposureB',L);put('maskB',M);put('supportB',v)
    else:assert sys.argv[1]=='test'
