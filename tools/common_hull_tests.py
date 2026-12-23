"""Finite invented-only comparison. No historical readers."""
from collections import Counter,defaultdict
from itertools import product
from pathlib import Path
from copy import deepcopy
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common_hull import paired,check,shortest,message
from free_hull_verify import uniquely_decodable
from free_hull_limits import start,check as resources


def cuts(w):
    for flags in product((False,True),repeat=len(w)-1):
        row=[]
        last=0
        for i,cut in enumerate(flags+(True,),1):
            if cut:
                row.append(w[last:i])
                last=i
        yield tuple(row)


def sources(xs):
    # Every split of every row. Retain all UD segmentations. No hull or SP.
    result=set()
    for rows in product(*(cuts(w) for w in xs)):
        pieces=[u for row in rows for u in row]
        if uniquely_decodable(set(pieces)):
            result.add(tuple(tuple(pieces.index(u) for u in row) for row in rows))
    return result


def equations(words,limit):
    # Direct comparison of tapes by grouping index strings with identical images.
    result=set()
    by_tape=defaultdict(list)
    for size in range(1,limit):
        for v in product(range(len(words)), repeat=size):
            s=message(words,v)
            for u in by_tape[s]:
                if len(u)+size<=limit:
                    result.add((len(u)+size,*sorted((u,v))))
            if 2*size<=limit:
                by_tape[s].append(v)
    return result


def power(w):
    return max(i for i in range(1,len(w)+1) if w[:len(w)//i]*i==w)


def matched_signals(x,y):
    def features(words):
        return [(len(w), power(w), Counter(w), words.index(w),
                 tuple(w.index(c) for c in w)) for w in words]
    assert features(x)==features(y)


def trials():
    a,b=('a','b','ab'),('a','b','ba')
    matched_signals(a,b)
    assert not check(a,b,paired(a,b)) and shortest(a,b)[0]==3
    g=('a','ax','xa','ay','ya','az','za')
    x,y=g+('xyz',),g+('xzy',)
    matched_signals(x,y)
    assert shortest(x,y) is None and not check(x,y,paired(x,y))
    assert any(p['trace'] for p in paired(x,y)['proofs'])
    # A cut moved on a common tape, and a merge.
    for u,v in [(('a','ba'),('ab','a')), (('a','a','b'), ('a','b','b')),
                (('a','b'),('z','z')), (('a','b','ab'),('a','b','c'))]:
        if u==('a','ba'):
            # Both split choices can still fit. A false cut need not be exposed.
            assert check(u,v,paired(u,v))
        else:
            assert not check(u,v,paired(u,v))
    assert ''.join(('a','a','ab'))==''.join(('a','aa','b'))
    assert not check(('a','a','ab'),('a','aa','b'),paired(('a','a','ab'),('a','aa','b')))
    # Bounded case: four free-hull generators can use two source letters, never one.
    w=('aa','ab','ba','bb')
    p=paired(w,w)
    assert check(w,w,p) and len(p['books'][0])==4
    assert min(len(set(sum(s,()))) for s in sources(w))==2
    # Agreement of output primitive exponents and length proportions is unnecessary.
    q=('x','yy','xyy')
    assert check(a,q,paired(a,q)) and power(q[1])==2
    good=paired(a,q)
    bad=paired(x,y)
    corruptions=[(a,q,dict(good,source=((0,),(0,),(0,1)))),
                 (a,q,dict(good,books=(('b','a'),('x','yy')))),
                 (a,q,{'proofs':good['proofs']}),(x,y,dict(bad,source=(),books=()))]
    missing=deepcopy(bad)
    missing['proofs'][0]['trace']=[]
    corruptions.append((x,y,missing))
    for u,v,rec in corruptions:
        try:
            check(u,v,rec)
        except ValueError:
            continue
        raise AssertionError('bad proof')
    # If only one pair commutes, a four-position witness shortcuts long powers.
    assert shortest(('a','aaaaaa'),('a','bbbbbb'))[0]==4
    # If both commute, compare actual power ratios.
    for m in range(2,7):
        u=('a','a'*m)
        v=('a','a'*(m+1))
        assert shortest(u,v)[0]==m+1 and min(equations(u,m+1)^equations(v,m+1))[0]==m+1


def exhaustive():
    letters=('a','b','aa','ab','ba','bb')
    counts=Counter()
    for n in range(1,4):
        seqs=list(product(letters,repeat=n))
        models={s:sources(s) for s in seqs}
        eq={s:equations(s,6) for s in seqs}
        for u,v in product(seqs,repeat=2):
            proof=paired(u,v)
            valid=check(u,v,proof)
            joint=models[u]&models[v]
            assert valid==bool(joint)
            if valid:
                assert sum(map(len,proof['source']))==min(sum(map(len,s)) for s in joint)
            test=shortest(u,v)
            differences=eq[u]^eq[v]
            if test:
                length,i,j=test
                assert not valid and length==len(i)+len(j)
                assert (message(u,i)==message(u,j)) != (message(v,i)==message(v,j))
                if length>6:
                    differences=equations(u,length)^equations(v,length)
                assert min(differences)[0]==length
                counts['cost_'+str(length)]+=1
            else:
                assert not differences
                counts['compatible' if valid else 'higher']+=1
    assert sum(counts.values())==47988
    return counts


if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode and len(sys.argv)==1
    stop=start()
    trials()
    print(json.dumps(dict(tiny=exhaustive(),metrics=resources()),sort_keys=True))
    stop.set()
