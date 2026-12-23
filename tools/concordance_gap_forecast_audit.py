"""Reconstruct all anonymous gap forecasts independently using verse bitmasks."""
from collections import Counter, defaultdict
from hashlib import sha256
import json

from tools.concordance_gap_audit import stream
from tools.concordance_gap_score import OUT
from tools.john_concordance import manuscript


def reconstruct(book):
    donor,_=stream("03")
    receiver,_=stream(book)
    clear=manuscript("03",reveal=True)
    words={}
    for v,(_,tape) in donor.items():
        for w,value in zip(tape,clear[v][1],strict=True):
            assert words.setdefault(w,value)==value
    bits=[defaultdict(int),defaultdict(int)]
    leaves=defaultdict(set)
    buckets=defaultdict(list)
    for v in donor.keys() & receiver.keys():
        leaf=receiver[v][0]
        if leaf%4==0:
            buckets[leaf].append(v)
    bit=1
    for g,vs in sorted(buckets.items()):
        order=sorted(vs,key=lambda v:(len(donor[v][1]),v))
        for v in order[:2*(len(vs)//2)]:
            for by,records in zip(bits,[donor,receiver]):
                for w in set(records[v][1]):
                    by[w]|=bit
            for w in receiver[v][1]:
                leaves[w].add(g)
            bit<<=1
    keys={}
    for w,b in bits[1].items():
        if b.bit_count()<3 or len(leaves[w])<2:
            continue
        high_n,high_d,ties=0,1,[]
        for y,c in bits[0].items():
            n,d=(b&c).bit_count(),(b|c).bit_count()
            if 2*n<d:
                continue
            if n*high_d>high_n*d:
                high_n,high_d,ties=n,d,[y]
            elif n*high_d==high_n*d:
                ties.append(y)
        if len(ties)==1:
            keys[w]=ties[0]

    def place(line,i,other):
        wc,dc=Counter(line),Counter(other)
        points=[(j,other.index(keys[w])) for j,w in enumerate(line)
                if wc[w]==1 and w in keys and dc[keys[w]]==1]
        before=[p for p in points if p[0]<i]
        after=[p for p in points if p[0]>i]
        if not before or not after:
            return None
        l,x=before[-1]
        r,y=after[0]
        if y-x<2:
            return None
        q,rem=divmod((i-l)*(y-x),r-l)
        p=max(x+1,min(y-1,x+q+(2*rem>=r-l)))
        return l,r,x,y,p
    found={}
    held=sorted(v for v in receiver if receiver[v][0]%4 and v in donor)
    for v in held:
        g,line=receiver[v]
        other=donor[v][1]
        candidates=[h for h in held if h!=v and h[0]==v[0]]
        rival=min(candidates,key=lambda h:(abs(len(other)-len(donor[h][1])),abs(h[1]-v[1]),h),default=None)
        for i,w in enumerate(line):
            if w in found or w in bits[1]:
                continue
            box=place(line,i,other)
            if box is None:
                continue
            l,r,x,y,p=box
            q,rem=divmod(i*(len(other)-1),len(line)-1)
            rank=q+(2*rem>=len(line)-1)
            if other[p]==other[rank]:
                continue
            wrong=place(line,i,donor[rival][1]) if rival else None
            def digest(w):
                return sha256(words[w].encode()).hexdigest()
            found[w]=dict(id=w,leaf=g,verse=list(v),slot=i,left=l,right=r,lo=x,hi=y,pos=p,absolute=rank,
                          target_length=len(line),donor_length=len(other),inside=x<rank<y,
                          interpolated=digest(other[p]),rank=digest(other[rank]),
                          foil=list(rival) if rival else None,wrong=digest(donor[rival][1][wrong[-1]]) if wrong else None)
    return list(found.values())


if __name__=="__main__":
    for book in ["01","05"]:
        rows=reconstruct(book)
        assert rows==json.loads((OUT/("forecasts_"+book+".json")).read_bytes())
        print(book,len(rows),"exactly reproduced without reading receiver answers")
