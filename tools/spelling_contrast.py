"""Blind form scorer and external label-side opportunity construction, no I/O."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from os.path import commonprefix
from spelling_rectangle import code,strip

METHODS=('raw','marginal','specificity')


def distance(a,b):
    # Unit cost insertion, deletion and substitution, no transpositions.
    prev=list(range(len(b)+1))
    for x in a:
        row=[prev[0]+1]
        for j,y in enumerate(b):
            row.append(min(prev[j]+(x!=y),row[-1]+1,prev[j+1]+1))
        prev=row
    return prev[-1]


def hashkey(q):
    return sha256(('form-contrast-v1\0'+'\0'.join(q)).encode()).digest(),q


def choices(forms,guard,cap):
    # Test-half grader only. Require one complete interpretation over all occurrences.
    labels={s:next(iter(v)) for s,v in forms.items() if len(v)==1 and None not in v}
    family=defaultdict(list)
    groups=defaultdict(list)
    for a,(lemma,cell) in labels.items():
        family[lemma].append(a)
        groups[cell,len(a)].append(a)
    selected={}
    for a,(lemma,cell) in labels.items():
        for b in family[lemma]:
            other=labels[b][1]
            if other==cell:continue
            n=len(commonprefix([a,b]))
            k=distance(a,b)
            cand=groups[other,len(b)]
            guard(len(cand))
            for c in cand:
                if labels[c][0]==lemma or not c.startswith(a[:n]):continue
                if n<min(len(a),len(c)) and c[n]==a[n]:continue
                guard(len(a)*len(c))
                if distance(a,c)!=k:continue
                assert len(commonprefix([a,c]))==n
                trial=(a,*sorted((b,c)))
                assert trial not in selected
                selected[trial]=b
                assert len(selected)<=250000
    n=len(selected)
    keep=sorted(selected,key=hashkey)[:cap]
    return [(t,selected[t]) for t in keep],dict(before=n,after=len(keep),
            before_queries=len({q[0] for q in selected}),unambiguous=len(labels))


def metric(p,q):
    a,b,pq=p
    d,e,de=q
    def compare(x,y):return 1+int(x>y)-int(x<y)
    return (compare(pq,de),compare(a*b,d*e),
            compare(Fraction(pq,max(1,a+b-pq)),Fraction(de,max(1,d+e-de))))


class Reader:
    def __init__(self,V,guard):
        # For each suffix index all prefixes including epsilon.
        self.index=defaultdict(set)
        self.guard=guard
        for w in V:
            for i in range(len(w)+1):
                self.index[w[i:]].add(w[:i])
        self.cache={}

    def count(self,x,y,removed):
        X,Y=self.index.get(x,set()),self.index.get(y,set())
        if (x,y) not in self.cache:
            self.guard(min(len(X),len(Y)))
            self.cache[x,y]=len(X&Y)
        # Subtract only the prefixes of removed forms. The same prefix can be hit twice.
        xs={w.removesuffix(x) for w in removed if w.endswith(x)}&X
        ys={w.removesuffix(y) for w in removed if w.endswith(y)}&Y
        return len(X)-len(xs),len(Y)-len(ys),self.cache[x,y]-len(((xs|ys)&X)&Y)

    def score(self,a,options):
        b,c=options
        assert len({a,b,c})==3
        return metric(*(self.count(*strip(a,z),{a,b,c}) for z in (b,c)))


def brute(V,a,b,c):
    # Direct independent search over an opposite vocabulary with the targets removed.
    U=V-{a,b,c}
    def measure(t):
        p=commonprefix([a,t])
        x,y=a[len(p):],t[len(p):]
        l=sum(w.endswith(x) for w in U)
        r=sum(w.endswith(y) for w in U)
        shared=sum(w[:len(w)-len(x)]+y in U for w in U if w.endswith(x))
        return [shared,l*r,Fraction(shared,l+r-shared) if shared else 0]
    return tuple(2 if x>y else 0 if x<y else 1 for x,y in zip(measure(b),measure(c)))


def mean(seq):
    seq=list(seq)
    if not seq:return None
    return sum(seq,Fraction(0))/len(seq)


def stats(data):
    if not data:return dict(queries=0,means=None)
    return dict(queries=len(data),means={m:str(mean(rows[i] for rows in data.values()))
                                        for i,m in enumerate(METHODS)})


def direction(V,offers,arm,guard):
    enc=lambda w:code(w,arm)
    W={enc(w) for w in V}
    assert len(W)==len(V)
    reader=Reader(W,guard)
    by=defaultdict(list)
    outcomes=[]
    verified=0
    for (a,b,c),true in offers:
        q,u,v=map(enc,(a,b,c))
        s=reader.score(q,(u,v))
        assert reader.score(q,(v,u))==tuple(2-j for j in s)
        if verified<16:
            assert s==brute(W,q,u,v)
            verified+=1
        assert true in (b,c)
        z=s if b==true else tuple(2-j for j in s)
        by[a].append(z)
        outcomes.append(z)
    scores={a:tuple(Fraction(sum(t),2*len(t)) for t in zip(*rows)) for a,rows in by.items()}
    counts={m:[sum(z[i]==k for z in outcomes) for k in (2,0,1)] for i,m in enumerate(METHODS)}
    return scores,outcomes,dict(**stats(scores),wins_losses_ties=counts,audited=verified)


def combine(dirs):
    prompts=set().union(*dirs)
    combined={a:tuple(mean(t) for t in zip(*(v[a] for v in dirs if a in v))) for a in prompts}
    result=stats(combined)
    if not combined:return result,False
    p,m=(Fraction(result['means'][s]) for s in METHODS[:2])
    return result,(len(combined)>=30 and p>=Fraction(3,5) and p-m>=Fraction(1,20)
                   and all(v and mean(r[0]-r[1] for r in v.values())>0 for v in dirs))


def tests():
    from itertools import permutations
    empty=lambda n:None
    words=[''.join(x) for k in range(1,3) for x in product('ab',repeat=k)]
    cases=0
    for flags in product([0,1],repeat=len(words)):
        V={w for w,h in zip(words,flags) if h}
        r=Reader(V,empty)
        for a,b,c in permutations(words,3):
            assert r.score(a,(b,c))==brute(V,a,b,c)
            cases+=1
    toy={'ab':{('1','X')},'ac':{('1','Y')},'ad':{('2','Y')},'ae':{('3','Y'),None}}
    offers,sumry=choices(toy,empty,10)
    assert offers==[(('ab','ac','ad'),'ac')]
    assert direction({'xb','xc','ab','ad'},offers,'plain',empty)[1]==[(2,2,2)]
    assert distance('ab','ba')==2 and distance('','b')==1
    assert not combine([{},{}])[1]
    print('contrast checks',cases)


if __name__=='__main__':tests()
