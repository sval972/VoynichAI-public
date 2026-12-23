"""Artificial events and publication only. No data adapter. Run using -I -B -S."""
from fractions import Fraction as Q
from itertools import permutations, product
from collections import Counter


def classify(nodes, campaigns, query):
    # Each campaign is a tuple of whole alternative edge sets, including
    # the empty set if the report itself could be uninformative.
    orders = list(permutations(nodes))
    outcomes, brute = set(), set()
    for choices in product(*campaigns.values()):
        edges = {(x,y) for group in choices for x,y in group}
        assert all(x in nodes and y in nodes for x,y in edges)
        reach = set(edges)
        for k in nodes:
            reach |= {(x,y) for x in nodes for y in nodes
                      if (x,k) in reach and (k,y) in reach}
        valid = [o for o in orders if all(o.index(x)<o.index(y) for x,y in edges)]
        assert bool(valid) == (not any((x,x) in reach for x in nodes))
        if not valid:
            continue
        for x,y in permutations(nodes,2):
            assert ((x,y) in reach) == all(o.index(x)<o.index(y) for o in valid)
        u,v = query
        assert u != v and u in nodes and v in nodes
        if (v,u) not in reach:
            outcomes.add(True)
        if (u,v) not in reach:
            outcomes.add(False)
    # Independent existential interpretation by testing each complete order.
    for o in orders:
        if all(any(all(o.index(x)<o.index(y) for x,y in a) for a in alts)
               for alts in campaigns.values()):
            brute.add(o.index(query[0]) < o.index(query[1]))
    assert outcomes == brute
    return {frozenset():'inconsistent', frozenset([True]):'forced',
            frozenset([False]):'incompatible', frozenset([True,False]):'open'}[frozenset(outcomes)]


def fixed(*edges):
    return (edges,)


def events():
    # G reserved, W writing, O outline, F fill, R repair.
    assert classify('GWOF', {'plan':fixed('GW','GO'), 'finish':fixed('OF','WF')}, 'WO')=='open'
    assert classify('OWF', {'one':fixed('OW','WF')}, 'WO')=='incompatible'
    assert classify('OWFR', {'late':fixed('WR','OR','FR','OF')}, 'WO')=='open'
    # A contact is either original outline over writing or later reinforcement.
    assert classify('WOR', {'layer':(('WO',),('WR','OR'))}, 'WO')=='open'
    assert classify('WO', {'weak':(('WO',),())}, 'WO')=='open'
    assert classify('WO', {'a':fixed('WO'),'b':fixed('OW')}, 'WO')=='inconsistent'
    assert classify(('W1','O1','W2','O2'),
                    dict(a=fixed(('W1','O1')),b=fixed(('O2','W2'))), ('W1','O1'))=='forced'
    # First contact has W before O but other outline work can start earlier.
    begins = {min(p.index('w'),p.index('W')) < min(p.index('o'),p.index('O'))
              for p in permutations('wWoO') if p.index('W')<p.index('O')}
    assert begins == {True,False}
    assert classify('WabF', {'a':fixed('Wa'),'b':fixed('bF')},'WF')=='open'
    assert classify('WaF', {'a':fixed('Wa'),'b':fixed('aF')},'WF')=='forced'
    # One campaign can be cited twice. A single source cannot get two votes.
    a = fixed('WO')
    cited = [('a',a),('a',a),('b',fixed('OF'))]
    evidence = dict(cited)
    assert len(evidence)==2 and classify('WOF',evidence,'WF')=='forced'
    assert classify('WOF',{k:v for k,v in cited if k!='a'},'WF')=='open'
    evidence['c']=fixed('WF')
    for omit in evidence:
        assert classify('WOF',{k:v for k,v in evidence.items() if k!=omit},'WF')=='forced'
    # Every directed graph of three events, every ordered query.
    pairs = tuple(permutations('WOF',2))
    results=Counter()
    for mask in product((0,1),repeat=6):
        campaign=fixed(*(edge for edge,take in zip(pairs,mask) if take))
        for q in pairs:
            results[classify('WOF',{'A':campaign},q)] += 1
    print('event queries',dict(results))


BOOKS = list(product((0,1), repeat=4))
SIZES = (4,1,1,1)


def score(y, counts, invert):
    data = [[truth ^ invert]*count for truth,count in zip(y,counts)]
    marks = sum(data,[])
    seen = [Q(sum(v),len(v)) for v in data if v]
    p = Q(sum(marks),len(marks)) if marks else None
    q = sum(seen)/len(seen) if seen else None
    lo,hi = Q(sum(seen),4), Q(sum(seen)+4-len(seen),4)
    # Independent compressed calculation and enumeration of completions
    n = sum(counts)
    m = sum(c>0 for c in counts)
    hits = sum(c*int(y[i]!=invert) for i,c in enumerate(counts))
    pagehits = sum(int(y[i]!=invert) for i,c in enumerate(counts) if c)
    assert p == (Q(hits,n) if n else None)
    assert q == (Q(pagehits,m) if m else None)
    for flip in (False,True):
        legal = [Q(sum(b),4) for b in BOOKS if all(
            all((b[i]^flip)==value for value in marks_i) for i,marks_i in enumerate(data))]
        assert (min(legal),max(legal)) == ((1-hi,1-lo) if flip else (lo,hi))
        if flip==bool(invert):
            assert Q(sum(y),4) in legal
    return p,q,lo,hi


def challenge():
    calls=0
    for y in BOOKS:
        truth=Q(sum(y),4)
        cases={'all':SIZES,'first':(4,0,0,0),'one':(1,1,1,1),
               'positive':tuple(a*b for a,b in zip(SIZES,y)),'none':(0,)*4}
        for k,mask in cases.items():
            s=score(y,mask,0)
            bad=score(y,mask,1)
            calls+=2
            if s[1] is not None:
                assert (3*s[1]+bad[1])/4 == Q(1,4)+s[1]/2
            if y in [(1,1,1,1),(1,1,0,0),(1,0,0,0)]:
                print(''.join(map(str,y)),k,*map(str,s))
        # Page inclusion independent of direction. Condition on nonempty.
        random=[]
        for flags in BOOKS:
            counts=tuple(a*b for a,b in zip(SIZES,flags))
            random.append(score(y,counts,0))
            score(y,counts,1)
            calls+=2
        assert random[0][1] is None
        assert sum(v[1] for v in random[1:])/15 == truth
        if y==(1,1,0,0):
            assert sum(v[0] for v in random[1:])/15 == Q(1,15)*(
                2+(1+Q(4,5)*2+Q(1,2)*2)+(Q(5,6)*2+Q(4,6)+Q(1,3))+Q(5,7))
            print('balanced, random nonempty crossing mean',sum(v[0] for v in random[1:])/15)
    assert calls==672
    print('reporting checks',calls)


def arithmetic():
    # 31 credited of 49. Remaining outcomes may be wrong or unresolved.
    totals = [(s,e,a) for s in range(50) for e in range(50)
              for a in range(50) if s+e+a==49 and 125*49<=200*s<127*49]
    assert {(s,e+a) for s,e,a in totals}=={(31,18)}
    conditional = {Q(s,s+e) for s,e,a in totals}
    assert min(conditional)==Q(31,49) and max(conditional)==1
    print('compatible error/abstention splits',len(totals))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('requires checks enabled')
    arithmetic()
    events()
    challenge()
