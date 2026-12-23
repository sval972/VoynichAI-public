"""Mathematical reader on supplied strings only. None means no prediction."""
from collections import Counter,defaultdict
from itertools import product
from os.path import commonprefix


def strip(a,b):
    i=0
    while i<min(len(a),len(b)) and a[i]==b[i]:
        i+=1
    return a[i:],b[i:]


def apply(c,x,y):
    return c[:len(c)-len(x)]+y if c.endswith(x) else None


def right(a,b,c):
    return apply(c,*strip(a,b))


def left(a,b,c):
    d=right(a[::-1],b[::-1],c[::-1])
    return None if d is None else d[::-1]


def cuts(a,b,c):
    # Separate enumeration of all paired stem lengths.
    for i in range(len(a)+1):
        for j in range(len(c)+1):
            if b[:i]==a[:i] and a[i:]==c[j:]:
                yield c[:j]+b[i:]


def key(c,arm):
    if arm=='plain':return c
    if arm=='private':return '\0'*(1+ord(c)%3)+c
    assert arm=='edge'
    if c=='a':return '0'
    return '0'+chr(0x10000+ord(c)//4)+chr(0x60000+ord(c)%4)+'1'


def code(w,arm):
    return None if w is None else ''.join(key(c,arm) for c in w)


def winner(hist):
    top=hist.most_common(2)
    if not top or len(top)>1 and top[0][1]==top[1][1]:return None
    return top[0][0]


def predictor(pairs,guard):
    # Donor path and separately constructed rule-count and context indexes.
    rows=defaultdict(list)
    totals=defaultdict(Counter)
    endings=defaultdict(Counter)
    omitted=defaultdict(Counter)
    for a,b in pairs:
        assert a and b
        x,y=strip(a,b)
        rows[x].append((a,b,y))
        p=commonprefix([a,b])
        rule=a[len(p):],b[len(p):]
        totals[rule[0]][rule]+=1
        for i in range(len(rule[0]),len(a)+1):
            tail=a[len(a)-i:]
            endings[tail][rule]+=1
            for w in {a,b}:omitted[w,tail][rule]+=1
        for w in {a,b}:omitted[w,None][rule]+=1

    def forecast(c):
        votes,context=Counter(),Counter()
        longest=-1
        grouped=Counter()
        for i in range(len(c)+1):
            x=c[len(c)-i:]
            group=rows.get(x,())
            guard(len(group))
            for a,b,y in group:
                if a==c or b==c:continue
                w=c[:len(c)-i]+y
                if not w:continue
                votes[w]+=1
                m=i
                while m<min(len(a),len(c)) and a[-1-m]==c[-1-m]:m+=1
                if m>longest:
                    context.clear()
                    longest=m
                if m==longest:context[w]+=1
            grouped.update(totals.get(x,{}))
        grouped-=omitted.get((c,None),Counter())
        grouped.pop((c,''),None)
        def audit(d):
            z={}
            for (x,y),n in d.items():
                tail=c.removesuffix(x)+y
                assert tail and tail not in z and n>0
                z[tail]=n
            best=max(z.values(),default=0)
            leaders=[s for s in z if z[s]==best]
            return z,leaders[0] if len(leaders)==1 else None
        checked,canonical=audit(grouped)
        assert votes==checked and winner(votes)==canonical
        special=Counter()
        for i in range(len(c),-1,-1):
            u=c[len(c)-i:]
            special=endings.get(u,Counter())-omitted.get((c,u),Counter())
            special.pop((c,''),None)
            if special:break
        checked,alt=audit(special)
        assert context==checked and winner(context)==alt
        return dict(vote=canonical,canonical=canonical,context=alt,copy=c)
    return forecast


def tests():
    from free_hull_verify import uniquely_decodable
    words=[''.join(t) for n in range(4) for t in product('ab',repeat=n)]
    keys=list(product(words[:7],repeat=2))
    count=transports=0
    for a,b,c in product(words,repeat=3):
        d=right(a,b,c)
        assert set(cuts(a,b,c))==(set() if d is None else {d})
        assert {x[::-1] for x in cuts(a[::-1],b[::-1],c[::-1])}==({left(a,b,c)}-{None})
        count+=1
        if d is not None:
            for x,y in keys:
                def h(w):return ''.join(x if k=='a' else y for k in w)
                assert right(h(a),h(b),h(c))==h(d)
                transports+=1
        for arm in ('private','edge'):
            r=right(*(code(w,arm) for w in (a,b,c)))
            if d is not None or arm=='private':assert r==code(d,arm)
    for arm in ('edge','private'):
        assert uniquely_decodable({key(x,arm) for x in 'abcdefg'})
    assert right('a','b','c') is None and right('00','01','10')=='11'
    assert right('ab','ac','db')=='dc'
    assert right('abc','ab','c')=='' and right('a','b','a')=='b'
    assert right('abab','abac','xbab')=='xbac'
    assert right('a','b','aa')=='ab' and left('a','b','aa')=='ba'
    assert len(list(cuts('abc','abd','zbc')))==2
    for t in ('x','y'):
        assert right(t+'b',t+'c','zf') is None
        assert right(*(code(w,'edge') for w in (t+'b',t+'c','zf')))==code('zg','edge')
    guard=lambda n:None
    p=predictor([('ud','ue'),('vd','ve'),('wid','wig'),('qid','lost'),('odd','qid')],guard)
    assert p('qid')==dict(vote='qie',canonical='qie',context='qig',copy='qid')
    assert predictor([('ud','ue'),('wd','wg')],guard)('zd')['vote'] is None
    assert predictor([('ac','a')],guard)('c')['vote'] is None
    print('rectangles, verified transports',count,transports)


if __name__=='__main__':tests()
