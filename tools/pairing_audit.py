"""Independent cut enumeration, EM and score replay on fixed offers."""
from collections import Counter, defaultdict
from math import fsum, log, prod


def replay(train,ready,expected):
    vocab=Counter(train)
    paths={}
    totals=[Counter() for _ in range(3)]
    positions=defaultdict(Counter)
    letters=Counter()
    nearby=defaultdict(set)
    for w,n in sorted(vocab.items()):
        nearby[len(w)].add(w)
        letters.update({c:k*n for c,k in Counter(w).items()})
        for i,c in enumerate(w+"$"):
            prev=("^^"+w)[:2+i][-2:]
            positions[len(w),i,prev][c]+=n
    def ways(w):
        return [(w[:a],w[a:-b],w[-b:]) for b in range(1,4) for a in range(1,4)
                if 1<=len(w)-a-b<=6]
    for w,n in sorted(vocab.items()):
        choices=ways(w)
        if choices:
            paths[w]=choices
            for row in choices:
                for j,s in enumerate(row):totals[j][s]+=n/len(choices)
    for _ in range(4):
        updated=[Counter() for _ in range(3)]
        for w,choices in paths.items():
            weights=[prod(t[s] for t,s in zip(totals,row)) for row in choices]
            norm=fsum(weights)
            for weight,row in zip(weights,choices):
                for j,s in enumerate(row):updated[j][s]+=vocab[w]*weight/norm
        totals=updated
    norm=prod(t.total() for t in totals)
    size=len(letters)+1
    def score(w):
        whole=fsum(prod(t[s] for t,s in zip(totals,row)) for row in ways(w))/norm if norm else 0.
        back=prod((1+letters[c])/(letters.total()+size) for c in w)*.5**len(w)
        tri=0.
        for i,c in enumerate(w+"$"):
            ctx=positions[len(w),i,("^^"+w)[:2+i][-2:]]
            tri+=log((1+ctx[c])/(ctx.total()+size+1))
        distance=min((sum(a!=b for a,b in zip(v,w)) for v in nearby[len(w)]),default=len(w))
        return log(.99*whole+.01*back),tri,-distance
    out=[0.,0.,0.]
    ties=[0,0,0]
    by_sheet=defaultdict(lambda:[0,[0.,0.,0.]])
    decisions=defaultdict(list)
    for sheet,words in ready:
        by_sheet[sheet][0]+=1
        votes=[]
        for j,vals in enumerate(zip(*(score(w) for w in words))):
            d=sum(vals[:2])-sum(vals[2:])
            tied=abs(d)<=1e-9
            h=.5 if tied else int(d>0)
            ties[j]+=tied;out[j]+=h;by_sheet[sheet][1][j]+=h
            votes.append(h)
        decisions[sheet].append(votes)
    assert out==expected["equivalent_correct"] and ties==expected["ties"]
    assert {s:[k/n for k in scores] for s,(n,scores) in by_sheet.items()}==expected["sheet_accuracy"]
    assert expected["sheet_offers"]=={s:len(v) for s,v in decisions.items()}
    assert expected["sheet_correct"]=={s:[sum(c) for c in zip(*v)] for s,v in decisions.items()}
    assert expected["sheet_ties"]=={s:[c.count(.5) for c in zip(*v)] for s,v in decisions.items()}
    assert set(expected["leave_one_out"])==set(decisions)
    for excluded in decisions:
        surviving=[row for s,rows in decisions.items() if s!=excluded for row in rows]
        n=len(surviving)
        acc=[sum(c)/n for c in zip(*surviving)] if n else None
        assert expected["leave_one_out"][excluded]==dict(offers=n,sheets=len(decisions)-1,
            accuracy=acc,gain=acc[0]-max(acc[1:]) if n else None)
