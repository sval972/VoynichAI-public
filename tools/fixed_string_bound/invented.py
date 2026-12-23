"""Invented cases exclusively. Exhaust all used substring sets up to the literal budget."""
import sys
from collections import Counter
from copy import deepcopy
from itertools import combinations,product
from pathlib import Path
from time import process_time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import producer as p
import checker as q


def all_sets(pool, k):
    for n in range(1,k+1):
        yield from combinations(pool,n)


def spelled(s,code):
    reach = {''}
    while reach:
        t = reach.pop()
        if t==s:
            return True
        reach.update(t+u for u in code if s.startswith(t+u))
    return False


def prefix_free(code):
    return all(not b.startswith(a) for a in code for b in code if a!=b)


def brute_pack(edges):
    for k in reversed(range(1,len(edges)+1)):
        for s in combinations(edges,k):
            if all(len(t)==len(set(t)) for t in ([v[i] for v in s if v[i]] for i in range(2))):
                return k
    return 0


def exhaust(words, totals):
    alphabet = set(''.join(words))
    n = len(alphabet)
    chunks = sorted({w[i:j] for w in words for i in range(len(w)) for j in range(i+1,len(w)+1)})
    codes = []
    for d in all_sets(chunks,n):
        totals['books']+=1
        if all(spelled(w,d) for w in words):
            codes.append(set(d))
    truth = set.intersection(*codes)
    r = p.inspect(words)
    q.verify(words,n,r)
    assert r['lower']<=min(map(len,codes))<=r['upper']
    if r['state']=='literal':
        assert codes==[alphabet]
    if r['state']=='compound':
        assert any(any(len(s)>1 for s in code) for code in codes)
    totals[r['state']]+=1
    totals['vocabularies']+=1
    totals['stronger_than_rank']+=r['lower']>r['rank']
    if r['powers'] is not None:
        predicted = [set(z) for z in product(*[[x*i for i in range(1,g+1) if g%i==0]
                                               for x,g in r['powers'].items()])]
        assert len(codes)==len(predicted) and all(d in predicted for d in codes)
        totals['saturated']+=1
    for x,d in r['proof'].items():
        assert q.one_possible(words,x,alphabet)==bool(d['compound'])
        if d['reason']:
            assert x in truth
        if d['r0']==n-1:
            assert bool(d['reason'])==(x in truth)
            totals['exact_signs']+=1
        if d['packs']:
            m,a,b = map(len,d['packs'])
            totals['first_last_improve']+=d['r0']+m<=n<d['r0']+max(a,b)
            totals['one_only_proof']+=d['reason']=='one'
    closure = p.suffix_closure(words)
    pr = p.inspect(closure)
    q.verify(closure,n,pr)
    for code in codes:
        if prefix_free(code):
            assert all(spelled(s,code) for s in closure)
            assert all(x in code for x,e in pr['proof'].items() if e['reason'])
            assert pr['lower']<=len(code)
    totals['prefix_stricter']+=pr['state']=='literal' and r['state']!='literal'


def checks():
    assert p.rank([[65537,1],[0,1]],2)==(0,1)
    assert q.rational([[65537,1],[0,1]],2)==2
    for mat in product(range(3),repeat=4):
        a,b,c,d = mat
        r = 2 if a*d!=b*c else int(any(mat))
        assert len(p.rank([mat[:2],mat[2:]],2))==q.rational([mat[:2],mat[2:]],2)==r
    neighbors = list(product([None,'a','b'],repeat=2))[1:]
    for mask in range(1<<len(neighbors)):
        edges = [e for i,e in enumerate(neighbors) if mask>>i&1]
        m = p.pack(edges)
        q.check_pack(edges,m)
        assert len(m)==brute_pack(edges)
    z = p.inspect([])
    q.verify([],0,z)
    assert z['state']=='vacuous'
    try:
        p.inspect([''])
    except ValueError:
        pass
    else:
        raise AssertionError
    # Counting different offsets of the same x-bearing codeword is unsound.
    assert len(p.pack([(None,'x'),('x',None)]))==2 and p.inspect(['xxx'])['state']=='compound'
    z = p.inspect(['y','xxy','xy','xz'])
    assert z['proof']['x']['reason']=='packing' and list(map(len,z['proof']['x']['packs']))==[2,3,2]
    assert p.inspect(['y','xyx'])['proof']['x']['compound']=='xyx'
    assert p.inspect(['xx','xxx'])['state']=='literal'
    assert p.inspect(['ab','a'])['state']=='compound'
    assert p.inspect(p.suffix_closure(['ab','a']))['state']=='literal'
    assert p.inspect(['a','b','ab'],3)['state']=='compound'
    assert p.inspect(['a','b','ab'])['state']=='literal'
    assert p.inspect(['a','b','a'],3)['state']=='literal'
    # Invented controls with explicitly known emissions. All spellings word-internal.
    controls = [
        ('literal',['a','b','c'],[(0,),(1,),(2,),(2,0,1)]),
        ('prefix',['ab','c'],[(0,),(1,),(0,1,0)]),
        ('repeated',['xyx','y'],[(0,),(1,),(0,0)]),
        ('larger_written',['ab','cd'],[(0,),(1,),(0,1)]),
        ('smaller_written',['aa','ab','ba','bb'],[(0,),(1,),(2,),(3,)]),
        ('two_inputs_one_output',['ab','ab','c'],[(0,),(1,),(2,)]),
        ('deleted_separator',['a','b'],[(0,1),(0,1,0,1)]),
        ('two_powers',['xx','yyy'],[(0,1),(0,0),(1,1)])]
    for title,code,seqs in controls:
        words = [''.join(code[i] for i in s) for s in seqs]
        z = p.inspect(words)
        n = z['n']
        q.verify(words,n,z)
        assert z['lower']<=len(set(code))
        if len(set(code))<=n and any(len(s)>1 for s in code):
            assert z['state']!='literal'
        print(title,'n/r/lower/upper',n,z['rank'],z['lower'],z['upper'],z['state'])
    assert p.inspect(['ab','abab'])['upper']==1
    assert p.inspect(['ab','a','b'])['lower']==2  # split of one emission
    assert p.inspect(['ab','ac'])['lower']==2  # copied sign error
    # One generator AB, repeated. Three overlapping pair profiles can exceed K.
    assert len(p.rank([[1,0],[2,1]],2))==2
    # A single missing codeword core can be arbitrarily long.
    t = 'x'+'a'*100+'x'
    assert p.inspect([t,'a'])['proof']['x']['compound']==t
    # Mutations must fail the separate checker.
    for mutation in ('rank','reason','witness','cover','upper','state'):
        words = ['y','xy','xz','xx'] if mutation=='cover' else ['xyx','y']
        z = deepcopy(p.inspect(words))
        if mutation=='rank':z['rank']=0
        if mutation=='reason':z['proof']['x']['reason']='literal'
        if mutation=='witness':z['witness']=(('x',),(('x',),))
        if mutation=='cover':z['proof']['x']['packs']=((),(),())
        if mutation=='upper':z['upper']=0
        if mutation=='state':z['state']='literal'
        try:
            q.verify(words,z['n'],z)
        except AssertionError:
            continue
        raise AssertionError(mutation)


def main():
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    checks()
    totals=Counter()
    for abc,size,limit in [('a',6,6),('ab',3,4),('abc',2,3)]:
        stock = [''.join(t) for k in range(1,size+1) for t in product(abc,repeat=k)]
        for words in all_sets(stock,limit):
            exhaust(words,totals)
            if process_time()>45:
                raise TimeoutError
    print(dict(totals),'cpu',process_time())


if __name__=='__main__':
    main()
