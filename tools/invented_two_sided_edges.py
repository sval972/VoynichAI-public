"""Fixed, nonoverlapping invented pairs. No files, inputs or corpus endpoints."""
from fractions import Fraction as F
from itertools import product,combinations
from math import comb
from collections import Counter,defaultdict


def strip(word,side):
    assert word
    if side=='L':
        return word.removesuffix('y'),int(word.endswith('y'))
    return word.removeprefix('q'),int(word.startswith('q'))


def emit(base,flag,side):
    return base+'y'*flag if side=='L' else 'q'*flag+base


def graph(lines):
    edges,excluded = [],0
    for page,words in lines:
        for i in range(1,len(words),2):
            l,y = strip(words[i-1],'L')
            r,q = strip(words[i],'R')
            if not l or not r:
                excluded += 1
                continue
            role = 'second' if i==1 else 'last' if i==len(words)-1 else 'interior'
            edges.append((('L',page,l,role),('R',page,r,role),y,q))
    return edges,excluded


def blocks(names):
    out = defaultdict(list)
    for i,v in enumerate(names):
        out[v].append(i)
    return list(out.values())


def masses(classes,marks,cues):
    # Exact weight on the full statistic, including forced contributions.
    poly = Counter({0:1})
    denominator = 1
    for idx in blocks(classes):
        n = len(idx)
        m = sum(marks[i] for i in idx)
        h = sum(cues[i] for i in idx)
        new = Counter()
        for x in range(max(0,h+m-n),min(h,m)+1):
            for k,c in poly.items():
                new[x+k] += c*comb(h,x)*comb(n-h,m-x)
        poly = new
        denominator *= comb(n,m)
    assert sum(poly.values())==denominator
    return poly


def direct(classes,marks):
    # Enumerate labeled edge subsets by matching the vertex sum vector.
    need = Counter(v for v,k in zip(classes,marks) if k)
    for subset in combinations(range(len(marks)),sum(marks)):
        if Counter(classes[i] for i in subset)==need:
            yield tuple(int(i in subset) for i in range(len(marks)))


def dot(y,q):
    return sum(i*j for i,j in zip(y,q,strict=True))


def tail(poly,t):
    return F(sum(n for k,n in poly.items() if k>=t),sum(poly.values()))


def all_states(L,R,y,q):
    # Margins are fixed for both. For every possible frozen opposite vector
    # verify the conditional law and rejection frequency by direct enumeration.
    Y,Q = list(direct(L,y)),list(direct(R,q))
    cm = {v:masses(R,q,v) for v in Y}
    rm = {w:masses(L,y,w) for w in Q}
    joint = Counter(dot(v,w) for v,w in product(Y,Q))
    assert sum(joint.values())==len(Y)*len(Q)
    assert all(cm[v]==Counter(dot(v,w) for w in Q) for v in Y)
    assert all(rm[w]==Counter(dot(v,w) for v in Y) for w in Q)
    both = {}
    for v,w in product(Y,Q):
        t = dot(v,w)
        both[v,w] = (tail(cm[v],t),tail(rm[w],t),tail(joint,t))
    assert all(20*sum(max(both[v,w][:2])<=F(1,20) for w in Q)<=len(Q) for v in Y)
    assert all(20*sum(max(both[v,w][:2])<=F(1,20) for v in Y)<=len(Y) for w in Q)
    # Under independent movement, either conditional mass averaged over
    # the other vector's labeled assignments reproduces the same total.
    assert sum(cm.values(),Counter())==sum(rm.values(),Counter())==joint
    return both


def partitions(n):
    if not n:
        yield ()
    else:
        for p in partitions(n-1):
            for i in range(max(p,default=-1)+2):
                yield p+(i,)


def check():
    totals = decisions = 0
    for n in range(1,5):
        binary = list(product((0,1),repeat=n))
        for L,R in product(partitions(n),repeat=2):
            seen = set()
            for v,w in product(binary,repeat=2):
                if (v,w) not in seen:
                    answers = all_states(L,R,v,w)
                    assert not seen.intersection(answers)
                    seen.update(answers)
                    totals += 1
                    decisions += len(answers)
            assert seen==set(product(binary,repeat=2))
    print('through 4 edges, margins and assignments',totals,decisions)
    for side in ['L','R']:
        for n in range(1,5):
            for z in product('ayq',repeat=n):
                raw = ''.join(z)
                base,f = strip(raw,side)
                assert emit(base,f,side)==raw
                if base:
                    forced = base.endswith('y') if side=='L' else base.startswith('q')
                    for b in (0,1):
                        assert (strip(emit(base,b,side),side)==(base,b))==(b==1 or not forced)
    items = [(1,('y','a','ay','qb','a','b')), (1,('a','q','ayy','qqb','a')),
             (2,('a','b','ay','qb'))]
    links,excluded = graph(items)
    assert len(links)==5 and excluded==2
    assert [edge[0][3] for edge in links]==['interior','last','interior','second','last']
    for side in (0,1):
        names = tuple(row[side] for row in links)
        marks = tuple(row[2+side] for row in links)
        for assignment in direct(names,marks):
            for vertex,f in zip(names,assignment):
                s,_,u,_ = vertex
                assert strip(emit(u,f,s),s)==(u,f)
    for n in (6,8):
        y = (1,)*(n//2)+(0,)*(n//2)
        fixed = tuple(range(n))
        one = (0,)*n
        p = F(1,comb(n,n//2))
        assert all_states(one,one,y,y)[y,y]==(p,p,p)
        assert all_states(fixed,one,y,y)[y,y]==(p,1,p)
        assert all_states(one,fixed,y,y)[y,y]==(1,p,p)
        # Two movable banks on disjoint halves. Each other half is fixed.
        a = one+tuple(i+1 for i in fixed)
        b = a[::-1]
        assert all_states(a,b,y+y,y+y)[y+y,y+y]==(p,p,p*p)
        # Same vertices and margins, opposite extremes of the overlap.
        assert all_states(one,one,y,y)[y,y[::-1]]==(1,1,1)
    for name,L,R,y,q in (
        ('cycle', '00112233','01122330','10101010','10101010'),
        ('unequal','000011122','011011012','101001011','111001000'),
        ('forced','00001111','00110011','00001111','11000011')):
        y,q = tuple(map(int,y)),tuple(map(int,q))
        print(name,all_states(tuple(L),tuple(R),y,q)[y,q])
    # Conditioning on the unpaired third word alone can select agreement.
    y = (1,)*3+(0,)*3
    assignments = list(product((0,1),repeat=6))
    accepted = []
    for q in assignments:
        lines = [(0,('a'+'y'*i,'q'*j+'b','c' if i==j else 'd')) for i,j in zip(y,q)]
        selected = [r for r in lines if r[1][-1]=='c']
        if len(selected)==6:
            accepted.append(q)
            edges,loss = graph(selected)
            L,R,Y,Q = zip(*edges)
            assert loss==0 and all_states(L,R,Y,Q)[Y,Q]==(F(1,20),)*3
    assert accepted==[y] and len(assignments)==64
    print('shared schedule success floor',float(F(99,100)**12))
    for n,lines,loss in [(5000,682,5),(12676,1575,31)]:
        print('pre-loss, post-loss bounds', (n+1)//2,(n+lines)//2,(n+1)//2-loss,(n+lines)//2)
        assert all(sum(k//2 for k in seq)==(sum(seq)-sum(k%2 for k in seq))//2
                   for seq in product(range(3,9),repeat=4))
    # Removing slots cannot enlarge a stratum's overlap width.
    for counts in product(range(4),repeat=4):
        def width(c):
            a,b,d,e = c
            n,h,m = sum(c),d+e,b+e
            w = min(h,m)-max(0,h+m-n)
            assert w==min(h,m,n-h,n-m)
            return w
        for part in product(*(range(z+1) for z in counts)):
            assert width(part)<=width(counts)
    widths = [(u,v) for u in range(94,211) for v in range(273,800) if 2*(u+v+2)==1132]
    assert max(u for u,v in widths)==210 and max(v for u,v in widths)==470


if __name__=='__main__':
    assert __debug__
    check()
