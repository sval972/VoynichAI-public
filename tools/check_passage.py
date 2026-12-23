"""Checks on inventions only, including complete type classes and interruption recovery."""
import sys,random,tempfile,itertools
from collections import defaultdict,Counter
from fractions import Fraction as F
from pathlib import Path
from math import factorial,prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
import passage as p,passage_verify as v
def exact(t):
    start,root,g=p.graph(t)
    names=list(g)
    mass=Counter()
    for seq in itertools.product(*(itertools.permutations(range(len(g[k]))) for k in names)):
        edges=dict(zip(names,seq))
        for u in names:
            for _ in range(len(names)):
                if u==root:break
                u=g[u][edges[u][0]]
            if u!=root:break
        else:
            s=p.spell(len(t),start,root,{k:[g[k][i] for i in edges[k]] for k in names})
            mass[s]+=1
    return mass
class Choices:
    def __init__(self,choices):self.choices=iter(choices);self.prob=F(1)
    def randrange(self,k):
        i=next(self.choices)
        assert 0<=i<k
        self.prob/=k
        return i
    def shuffle(self,x):
        for i in reversed(range(1,len(x))):
            j=self.randrange(i+1)
            x[i],x[j]=x[j],x[i]
def tests():
    classes=defaultdict(set)
    for n in range(3,10):
        for t in map(''.join,itertools.product('ab',repeat=n)):
            classes[t[:2],t[-2:],tuple(sorted(zip(t,t[1:],t[2:])))].add(t)
    for strings in classes.values():
        t=min(strings)
        ways=exact(t)
        assert ways.keys()==strings and len(set(ways.values()))==1
        assert next(iter(ways.values()))==prod(factorial(i) for i in Counter(zip(t,t[1:],t[2:])).values())
        assert all(p.tri(t,p.graph(t),random.Random(j)) in strings for j in range(6))
    t='aabababba'
    mass=Counter()
    for choice in itertools.product(range(3),range(2),range(2)):
        rng=Choices(choice)
        mass[p.tri(t,p.graph(t),rng)]+=rng.prob
        assert next(rng.choices,None) is None
    assert set(mass)==set(exact(t)) and set(mass.values())=={F(1,3)}
    assert p.tri('a'*17,p.graph('a'*17),random.Random(1))=='a'*17
    print(len(classes),'classes, asymmetric law',mass)
    bank=[['aba',x,'zzz'] for x in ['aba','aba','aca','axa','bba','aaaa']]
    pages=['p']*3+['r','p','p']
    bins=p.blocks(bank,pages)
    assert bins==[[(0,1),(1,1),(2,1)]]
    possibilities=Counter()
    class Uniform:
        def shuffle(self,x):x[:]=perm
    for perm in itertools.permutations(['aba','aba','aca']):
        z=p.words(bank,bins,Uniform())
        assert z[3:]==list(map(''.join,bank[3:]))
        v.preserved(list(map(''.join,bank)),bank,pages,z,'word')
        possibilities[tuple(z)]+=1
    assert len(possibilities)==3 and set(possibilities.values())=={2}
    tag='abcdefghijklmno'
    lines=[tag*2,'xx'+tag,'r'*16,tag,'r'*16,'z'*15]
    qs=[0,0,0,1,2,3]
    assert p.hits(lines[:2],qs[:2],p.index(lines[:2],qs[:2]))==[0,0]
    assert p.hits([tag],[4],p.index([tag[:7],tag[7:]],[0,1]))==[0]
    assert p.hits([tag],[4],p.index([tag[:8]+'?'+tag[9:]],[0]))==[0]
    db=p.index(lines,qs)
    assert p.hits([tag],[3],db)==[3]
    assert p.hits(['r'*16],[2],db)==[1]
    assert p.hits([tag],[1],db)==[1]
    randoms=random.Random(3)
    for _ in range(60):
        sample=lines if _==0 else [randoms.choice(lines) for j in qs]
        masks=p.hits(sample,qs,db)
        assert masks==v.lookup(sample,qs,{k[::-1]:x for k,x in db.items()})
        scores=v.recompute(masks,qs,4)
        for drop in range(-1,4):
            vals=[]
            for q in range(4):
                if drop==q:continue
                ref=[s for s,j in zip(lines,qs) if j not in (drop,q)]
                a=[any(t[j:j+15] in s for j in range(len(t)-14) for s in ref)
                   for t,r in zip(sample,qs) if r==q]
                vals.append(F(sum(a),len(a)))
            assert sum(vals)/3==(scores[drop+1]*len(vals)/3)
        assert scores==[F(*x) for x in p.rates(qs,masks,4)]
    detail,pairs,runs=v.detail(v.position_index(lines),qs,lines,list('abcdef'),[[t] for t in lines],[[] for t in lines])
    assert len(pairs)==3 and len(runs)==6 and detail['paired_starts']==7 and detail['same_word']==3
    for arm in p.ARMS:
        with tempfile.TemporaryDirectory(dir=p.P) as d1,tempfile.TemporaryDirectory(dir=p.P) as d2:
            def run(d,ix):p.batch(Path(d),'mock',arm,bank,pages,qs,4,ix)
            run(d1,range(4));run(d2,range(2))
            (Path(d2)/f'mock.{arm}.2.part').write_bytes(b'broken')
            run(d2,range(4))
            assert {f.name:f.read_bytes() for f in Path(d1).iterdir()}=={f.name:f.read_bytes() for f in Path(d2).iterdir()}
    assert v.screen([F(1,2)]*2,[[F(i,1000)]*2 for i in range(199)])['passed']
    assert not v.screen([F(1,2)]*2,[[F(0)]*2 for i in range(199)])['passed']
    print('PASS fixed dictionary, deletions, word blocks, overlap merging, stable resume and gates')
if __name__=='__main__':
    assert __debug__
    tests()
