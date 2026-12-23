from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ue_run import *
def toy(h,i,line):
    import re
    a=re.split('[.,]',line)
    r=c.make(h,i,a)
    r['d']=[x=='.' for x in line if x in '.,']
    r['ids']=choices(r['n'],r['last'],r['d']) if len(a)>2 else []
    return r|dict(kind='P0',follow='unknown',label='train')
def words():
    n=0
    for length in range(1,7):
        for letters in product('ab',repeat=length):
            t=''.join(letters)
            terms={t[i:j] for i in range(length) for j in range(i+1,length+1)}
            for marks in product(('',',','.'),repeat=length-1):
                r=toy('s',1,t[0]+''.join(x+y for x,y in zip(marks,letters[1:])))
                z=occurrence([r],terms)
                D,P=audit.certain_possible([r])
                for v,L in z.items():
                    assert any(x[1] for x in L)==(v in D)
                    assert any(x[2] for x in L)==(v in P)
                    assert len(L)==sum(t.startswith(v,i) for i in range(length))
                n+=1
    assert n==18662
def exact(R):
    T=queries(R);G=grade(R,T)
    check=joint.solve(R,T,G)
    vals=[]
    for lines in product(*map(audit.legal,R)):
        laws=[dict(a=v,d=[True]*(len(v)-1),h=r['h']) for r,v in zip(R,lines)]
        z=audit.direct(R,T,laws)
        vals.append(F(audit.summary(R,z,0)[2]))
    assert [min(vals),max(vals)]==list(map(F,check['bounds']))
    return check
def cases():
    R=[toy('q1-1',1,'zz.aa.ba'),toy('q2-1',1,'b,a,a')]
    assert exact(R)['bounds']==['-1','1']
    for x in ['b,a,a','aa.b,a','a,a,b,a','ba,a,a']:
        for y in ['aa.ba','a,a,b,a','b,a,a','aa,ba']:
            exact([R[0],toy('q2-1',1,x),toy('q3-1',1,y)])
    exact([*R,toy('q2-1',2,'x.ba.aa')])
    # The same spelling on another page of the query sheet is unavailable.
    T=queries(R)
    assert receipt(R,T,[R[0],R[0]])['rates']['S']==['1','1','0']
    assert receipt(R,T,[toy('q1-2',1,'ba')])['rates']['S']==['0','1','-1']
    assert receipt(R,T,[toy('h',1,'bb'),toy('g',2,'ax')])['rates']['S']==['1','1','0']
    assert grade(R,T,[toy('h',1,'b.a.xy')])[0][0]['kind']=='internal_cut'
    assert grade(R,T,[toy('h',1,'xbaa')])[0][0]['kind']=='inside_token'
    assert receipt(R,T,[toy('h',1,'b,a.xy')])['rates']['P']==['0','1','-1']
    # A position swap changes the fate of a cross-boundary spelling in another sheet.
    r=toy('q1-1',1,'z.aa.ba')
    assert index([r],{'za','zb'})!=index([r|dict(a=['z','ba','aa'])],{'za','zb'})
    # A cut can create either a new or an attested suffix using real English words.
    assert c.wrap(['mix','rye','bread'],11,True)[0]==['mix','rye','bre']
    for book,sign in [('meal rye',1),('meal bread',-1)]:
        assert int('bre' not in book)-int('rye' not in book)==sign
    assert c.wrap(['mix','rye','bread'],11,False)==[['mix','rye'],['bread']]
    assert absent(['q1-1'],'q1-1')
    A=[toy('q'+str(i)+'-1',i,'xx.abca.aa.abca.ba.ba') for i in range(1,7)]
    A+=[toy('q20-1',11,'c.deed.aa.feed'),toy('q3-1',9,'x.a.b.a')]
    B=A[:-1]+[toy('q3-1',9,'x.a,b.a')]
    for w,Q in zip(f.W,(A,B)):
        res=analysis(Q,w)
        audit.audit(Q,w,json.loads(json.dumps(res)))
        assert res['coherent']['bounds'][0]==res['coherent']['bounds'][1]
    common(dict(IT=A,ZL=B))
    c.trial(dict(IT=A,ZL=B),1001)
    for t in ['a'*k for k in range(5,50)]:
        Q=[toy('q2-1',1,t)]
        assert queries(Q,'suffix')==audit.query(Q,True)
    print('legal readings, coherent assignments, exclusions, refits, dual views, diagnostics and audit passed')
if __name__=='__main__':
    f.verify();words();cases()
