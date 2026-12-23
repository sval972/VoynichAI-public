"""Anonymous ordered word-pair inputs, opaque predecessor slots and randomized alternatives."""
from bisect import bisect_left,bisect_right
from collections import Counter,defaultdict
from hashlib import sha256
from random import Random
from fractions import Fraction

NAMES=('whole','last2','last1','one_one','echo','shuffle','tie')


def seed(*fields):
    import json
    return int.from_bytes(sha256(json.dumps(['previous-1',*fields],ensure_ascii=True,separators=(',',':')).encode()).digest(),'big')


def end(w):
    assert w and '\0' not in w
    return ('\0'+w)[-2:]


def key(w,k):
    return w if k==0 else end(w) if k==2 else w[-1]


def decision(z):
    a,b,c,d=z
    return int((a+1)*(d+1)>(b+1)*(c+1))-int((a+1)*(d+1)<(b+1)*(c+1))


def check_score(z):
    a,b,c,d=z
    x=Fraction(a+1,b+1)
    y=Fraction(c+1,d+1)
    return (x>y)-(x<y)


def order(block,n):
    # Positions are local edge ordinals, never answers or original sentence IDs.
    ranks=[seed('shuffle',block,i) for i in range(n)]
    return sorted(range(n),key=lambda i:(ranks[i],i))


class Model:
    def __init__(self,blocks):
        self.blocks=[]
        self.freq=[Counter() for _ in range(4)]
        self.by_id=defaultdict(list)
        self.by_target=defaultdict(list)
        self.post=[defaultdict(list) for _ in range(4)]
        for n,block in enumerate(blocks):
            if not block:continue
            j=len(self.blocks)
            p=order(n,len(block))
            inv=[None]*len(p)
            for t,i in enumerate(p):inv[i]=t
            self.blocks.append((block,p,inv))
            for i,(l,r) in enumerate(block):
                pos=(j,i)
                self.by_id[l].append(pos)
                self.by_target[r].append(pos)
                for k,(lhs,rhs) in enumerate(((l,('\0'+r)[-2:]),(('\0'+l)[-2:],('\0'+r)[-2:]),(l[-1],('\0'+r)[-2:]),(l[-1],r[-1]))):
                    self.post[k][lhs,rhs].append(pos)
                for k,(x,y) in enumerate(((l,end(r)),(end(l),end(r)),(l[-1],end(r)),(l[-1],r[-1]))):
                    self.freq[k][x,y]+=1

    def offer(self,pair,slots):
        # Make exact leave-two-form-out counts from sufficient statistics.
        removed=defaultdict(set)
        for w in pair:
            for j,i in self.by_id.get(w,[])+self.by_target.get(w,[]):removed[j].add(i)
        minus=[Counter() for _ in self.freq]
        cuts={}
        for j,bad in removed.items():
            block,p,inv=self.blocks[j]
            cuts[j]=sorted(inv[i] for i in bad),[v-i for i,v in enumerate(sorted(bad))]
            for i in bad:
                u,w=block[i]
                for k,(x,y) in enumerate(((u,end(w)),(end(u),end(w)),(u[-1],end(w)),(u[-1],w[-1]))):
                    minus[k][x,y]+=1
        leaders={u for s in slots for u in s}
        check=[Counter() for _ in self.freq]
        # Independent refit on relevant positions. Neither offered form in either role.
        for k,idx in enumerate(self.post):
            for cue in {key(u,(0,2,1,1)[k]) for u in leaders}:
                for e in {w[-1] if k==3 else end(w) for w in pair}:
                    check[k][cue,e]=sum(1 for j,i in idx.get((cue,e),())
                        if all(w not in pair for w in self.blocks[j][0][i]))
        shifted=Counter()
        # Restrict a seeded total order on predecessors after exclusions.
        relevant=defaultdict(list)
        freq=Counter()
        for u in leaders:
            for j,i in self.by_id.get(u,()):
                block,p,inv=self.blocks[j]
                if i in removed.get(j,()):continue
                freq[u]+=1
                relevant[j].append((u,i))
                rank=inv[i]
                if j in cuts:
                    bad_order,skips=cuts[j]
                    rank-=bisect_left(bad_order,rank)
                    rank+=bisect_right(skips,rank)
                assert rank not in removed.get(j,())
                shifted[u,end(block[rank][1])]+=1
        # Independently select the same ordinal of the filtered natural order by binary search.
        other=Counter()
        for j in relevant:
            block,p,inv=self.blocks[j]
            if j not in removed:
                # Untouched blocks only require looking up the ordered rows of interest.
                for u,i in relevant[j]:
                    assert p[inv[i]]==i
                    other[u,end(block[inv[i]][1])]+=1
            else:
                drop=sorted(removed[j])
                before=sorted(inv[i] for i in drop)
                for l,i in relevant[j]:
                    goal=inv[i]+1-bisect_right(before,inv[i])
                    lo,hi=0,len(block)-1
                    while lo<hi:
                        mid=(lo+hi)//2
                        if mid+1-bisect_right(drop,mid)>=goal:hi=mid
                        else:lo=mid+1
                    assert lo not in removed[j] and lo+1-bisect_right(drop,lo)==goal
                    other[l,end(block[lo][1])]+=1
        assert shifted==other
        def score(s,options):
            assert len(set(s+options))==4 and set(options)==set(pair)
            decisions=[]
            for k,width in enumerate((0,2,1,1)):
                coordinates=[(key(u,width),w[-1] if k==3 else end(w)) for u in s for w in options]
                cells=[self.freq[k][x]-minus[k][x] for x in coordinates]
                ref=[check[k][x] for x in coordinates]
                assert cells==ref and min(cells)>=0
                assert decision(cells)==check_score(ref)
                decisions.append(decision(cells))
            matches=[int(end(u)==end(w)) for u in s for w in options]
            echo=decision(matches)
            assert echo==((matches[0]+matches[3]>matches[1]+matches[2])-(matches[0]+matches[3]<matches[1]+matches[2]))
            sh=[shifted[u,end(w)] for u in s for w in options]
            assert check_score(sh)==decision(sh)
            return tuple(decisions+[echo,decision(sh),0])
        outcomes=[]
        for s in slots:
            row=score(s,pair)
            assert score(s,pair[::-1])==score(s[::-1],pair)==tuple(-k for k in row)
            outcomes.append((row,sum(bool(freq[u]) for u in s)))
        return outcomes
