"""Independent permutations of labelled occurrences and exhaustive complete paths."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from itertools import permutations,product
from fractions import Fraction as F
import repeat_measure as m
import repeat_reverse as r
import repeat_admit as a

def edges(words):
    return sum(i==j for i,j in zip(words,words[1:]))
def labels(u,v):
    seq=u+v
    slots=[[i for i,x in enumerate(seq) if len(x)==n] for n in sorted(set(map(len,seq)))]
    for perm in product(*(permutations(s) for s in slots)):
        z=list(seq)
        for dest,source in zip(slots,perm):
            for i,j in zip(dest,source):z[i]=seq[j]
        yield tuple(z[:len(u)]),tuple(z[len(u):])
def avg(items):
    w=list(items)
    return F(sum(w),len(w))
def expect(u,v):
    A=edges(u)+edges(v)
    L=sum(avg(edges(x) for x,_ in labels(z,())) for z in (u,v))
    P=avg(edges(x)+edges(y) for x,y in labels(u,v))
    return (A-L,L-P,A-P,A,L,P)
def calc(u,v):
    return tuple(m.score(*(m.line(('left',*t,'right')) for t in (u,v))))
def raw(s):
    z=s.replace(',','.').split('.')
    return dict(segments=z,boundaries=['certain' if x=='.' else 'uncertain' for x in s if x in '.,'])
def test():
    assert calc('aaa','aab')[:2]==(F(1,3),0) and calc('aaa','aba')[:2]==(F(-2,3),0)
    assert calc('aaa','abc')[:2]==(0,F(2,5)) and calc('abc','abc')[:2]==(0,F(-4,5))
    assert calc('aaa','bcd')[3]==2 and calc('abc','def')==(0,)*6
    assert calc('aba','aab')[0]<0<calc(('ab','a'),'aab')[0]
    assert calc('aab','aac')[1]<0<calc(('aa','b'),'aac')[1]
    samples=list(product(('a','b','cc'),repeat=2))+[tuple(t) for t in ('aaa','aab','aba','abb','abc')]+[('a','b','cc')]
    for x,y in product(samples,repeat=2):
        assert calc(x,y)==expect(x,y)
        assert calc(x,y)==r.ref([(len(t),t) for t in ('l',*x,'r')],[(len(t),t) for t in ('l',*y,'r')])
    # Equal number of cuts and same string, distinct offsets. Shared doubtful cut remains optional.
    t=m.states(raw('l.a.bc.d.f.r'),raw('l.ab.c.d.f.r'))
    assert len(t[0])==4
    assert len(m.states(raw('l.a,b.c.d.r'),raw('l.a,b.c.d.r'))[0])==2
    assert len(m.states(raw('l.a.b.c,d.r'),raw('l.z.b.c,d.r'))[0])==4
    moved=m.states(raw('l,a.a.b.c.r'),raw('l.a.a.b.c.r'))[0]
    assert [m.line(t)[0] for t in moved]==[0,1]
    assert list(m.segment([True,False,True,True]))==[(0,1),(2,4)]
    left,middle,right=[('xx','b','b')],[('a','a','b'),('aa','b')],[('xx','xx','xx')]
    forms=[left,middle,right]
    X=[[[calc(i,j) for j in b] for i in z] for z,b in zip(forms,forms[1:])]
    assert sum(max(x[1] for u in t for x in u) for t in X)==F(22,15)
    assert m.best(X,[[0],[0,1],[0]],1,-1)[0]==1
    families=[left,middle,right,[tuple('aab'),tuple('aba')],[tuple('aac'),('aa','c'),('a','ac')]]
    paths=0
    for versions in product(families,repeat=3):
        opts=[list(range(len(t))) for t in versions]
        mats=m.solve([[m.line(['p',*s,'r']) for s in t] for t in versions])
        rev=[{(i,j):v for i,row in enumerate(M) for j,v in enumerate(row)} for M in mats]
        for j,d in product(range(3),(1,-1)):
            expected=min((d*sum(x[k][p][q][j] for k,(p,q) in enumerate(zip(path,path[1:]))),path)
                         for path in product(*opts) for x in [mats])
            value,indices=m.best(mats,opts,j,d)
            assert (d*value,indices)==expected and (value,indices)==r.backwards(rev,opts,j,d)
            paths+=1
    # End-to-end panels include unequal links per sheet, changed streams, gaps and role versions.
    rec={}
    counts=dict(rows={},chains=[],summary={'all':dict(links=0,identical_links=0)})
    for i,n in enumerate((2,4,5)):
        chain=[f'{i}.{j}' for j in range(n)]
        counts['chains'].append(chain)
        counts['summary']['all']['links']+=n-1
        for j,k in enumerate(chain):
            x,y=raw('l.a,a.b.x.r'),raw('l.a.a.b.x.r' if i!=2 or j!=2 else 'l.a.a.c,d.r')
            rec['IT',k],rec['ZL',k]=x,y
            t=counts['rows'][k]=dict(sheet='q'+str(i//2)+'-'+str(i),label=['train','validation'][i%2],**a.plan(x,y))
            if j and t['same'] and counts['rows'][chain[j-1]]['same']:counts['summary']['all']['identical_links']+=1
    out=[]
    for keys in counts['chains']:
        line,mat=m.chain(keys,rec)
        meta=[counts['rows'][k] for k in keys]
        out.append(dict(sheet=meta[0]['sheet'],split=meta[0]['label'],rows=line,all=m.reduce_chain(line,mat,[True]*len(mat)),
          common=m.reduce_chain(line,mat,[x['same'] and y['same'] for x,y in zip(meta,meta[1:])])))
    totals={f:m.aggregate(out,f) for f in ('all','common')}
    assert r.verify(counts,out,totals)==8
    totals['common']['joint']['total']['overall'][2]+=1
    try:r.verify(counts,out,totals)
    except AssertionError:pass
    else:raise ValueError('accepted wrong denominator')
    print(len(samples)**2,'permutation cases;',paths,'extrema; conflicting middle, mixed streams, path and denominator checks passed')
if __name__=='__main__':
    assert __debug__
    test()
