"""Exact tests and invented zero-grounding examples."""
import sys,itertools,math
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import inscribe_frame as g,inscribe_model as m,inscribe_independent as a,inscribe_score as s

def test():
    import inscribe_run as run
    from inscribe_check import fixture
    rows=[(fixture(page=p,locus_id=p+'.1'),'A','1') for p in ('f2r','f2v')]
    rows.append((fixture('ccc',locator='='),'B','1'))
    reg,meta,counts=g.dictionary(rows,{'A':1,'B':2},{'f2r':'H','f2v':'H'})
    assert len(reg['IT'])==2 and counts['IT']['all']['types']==1
    assert not g.fit({},[],reg['IT'],1)[1] and g.fit({},[],reg['IT'],0)[1]=={'abba':{'A'}}
    # Each of two disjoint questions gets the single listed flag in 2 of 4 allocations.
    allocations=[(x in (0,1),x in (2,3)) for x in range(4)]
    assert all(sum(a)==1 for a in allocations) and sum(a[0] for a in allocations)==2
    assert not run.shifts('121','010') and run.shifts('121','100')
    C=Counter(['a','aa','abc','abd','abb','ab','cc','c','b','acc','adc','abc'])
    def exact(w):
        pre='^'
        p=F(1)
        for y in w+'$':
            tape=['^'+x+'$' for x in C.elements()]
            den=sum(x.count(pre) for x in tape)+(25 if pre=='^' else 26)
            num=1+sum(sum(x[j:j+2]==pre+y for j in range(len(x)-1)) for x in tape)
            p*=F(num,den)
            pre=y
        return (C[w]+len(C)*p)/(sum(C.values())+len(C))
    law=m.law(C)
    for t in ['aaaaa','aaaaaa','abcdab','abcabd','ababaaa']:
        pairs=g.choices(t)
        assert len(pairs)==len(t)-3
        p=law(pairs)
        weights=[exact(x)*exact(y) for x,y in pairs]
        types=sorted(set(itertools.chain(*pairs)))
        for flags in itertools.product((0,1),repeat=len(types)):
            L=dict(zip(types,flags))
            b=g.boost(pairs,{x for x in L if L[x]})
            q=m.reweight(p,b)
            z=[v*2**(L[x]+L[y]) for v,(x,y) in zip(weights,pairs)]
            for j in range(len(pairs)):
                a.close(p[j],math.log2(weights[j]/sum(weights)))
                a.close(q[j],math.log2(z[j]/sum(z)))
                a.close(q[j]-p[j],b[j]-math.log2(sum(z)/sum(weights)))
            if sum(flags) in (0,len(types)):assert p==q
    assert g.choices('abcde')==[('ab','cde'),('abc','de')]
    assert s.best([-.5,-.5,-4])==(0,1)
    # One movable positive, fixed spelling in another cell, repeated spellings.
    cells={(3,'a','a',0):['aaa','aba','aca'],(2,'b','b',0):['bb']}
    assert {tuple(sorted(m.shuffle('toy',2,j,cells,{'aaa','bb'}))) for j in range(99)}=={(x,'bb') for x in cells[3,'a','a',0]}
    labels=[('q2-a',1,'abc','Ls'),('q2-a',1,'abc','Ls'),('q2-a',1,'abb','Lf'),
            ('q3-a',2,'abc','L0'),('q4-a',3,'abd','Lc'),('q1-a',0,'cc','L0')]
    bag={(f,'q%d-a'%(f+1)):C for f in range(5)}
    q=[(i,h,x) for i,h in bag for x in ['abcabd','abdcde','ccabb','aaaabb','aaaabb']]
    positions=[['i'+str(i),'P0',1,h,f,'train'] for i,(f,h,t) in enumerate(q)]
    data=m.table('toy',bag,q,labels)
    run.audit_table(data,positions,g.capacity(bag,q,labels))
    assert data==m.table('toy',bag,q,labels[1:])
    assert data['questions'][0]['drops'][1]==data['questions'][0]['b']
    assert 'cc' not in g.fit(bag,q,labels,0)[1]
    try:g.fit(bag,q,labels+[('q1-a',4,'abc','L0')],0)
    except ValueError:pass
    else:raise AssertionError
    before=g.encode(data)
    for grade in (0,1):
        res=s.score('toy',data,positions,[grade]*len(q),{tuple(positions[0])})
        run.audit_moves(res,data['questions'])
        a.check(run.json.loads(g.encode(res)),data['questions'],positions,[grade]*len(q))
    assert before==g.encode(data)
    t=data['questions'][:3]
    pos=[list(x) for x in positions[:3]]
    pos[2][3]='second'
    sens=m.sensitivity('toy',t,pos)
    a.sensitivity(t,pos,sens)
    for law in 'pq':
        outcomes=[]
        for ks in itertools.product(*(range(len(x['p'])) for x in t)):
            pr=math.prod(2**x[law][j] for x,j in zip(t,ks))
            value=sum(w*(x['q'][j]-x['p'][j]) for x,j,w in zip(t,ks,[.25,.25,.5]))
            outcomes.append((pr,value))
        mean=sum(p*x for p,x in outcomes)
        a.close(mean,sens['summary'][law]['mean'])
        a.close(sum(p*(x-mean)**2 for p,x in outcomes),sens['summary'][law]['var'])
    print('PASS exhaustive flags and cuts, ownership, duplicates, drops, tie, fixed predictions and joint law')
if __name__=='__main__':test()
