"""Precision check of the predeclared work-wide score mobility gate only."""
from collections import Counter,defaultdict
from itertools import product,permutations
from math import comb
from fractions import Fraction as F
from functools import lru_cache
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import am302_positions as pos
import am302_audit as audit


def feasible(pages,k):
    # Slot IDs only in memory. One gate, no new endpoint.
    world=defaultdict(Counter)
    local=defaultdict(lambda:defaultdict(Counter))
    possible=defaultdict(set)
    def key(word):
        return len(word[0]),word[1]
    for p,lines in pages.items():
        for row in lines:
            for word in row:
                a,x=key(word),word[0]
                world[a][x]+=1
                local[p][a][x]+=1
                possible[x].add(a)
    total=sum(c.total() for c in world.values())
    slots=set()
    witnessed=set()
    for p,lines in pages.items():
        n=total-sum(map(len,lines))
        assert n>=k
        # Max and min counts outside given this assignment.
        @lru_cache(None)
        def changes(a):
            low,high=n,0
            independent=set()
            for x in world[a]:
                lo=hi=0
                inside={1}
                for b in possible[x]:
                    z=world[b].total()-(b==a)
                    f=world[b][x]-(b==a)
                    u=local[p][b].total()-(b==a)
                    lo+=max(0,f-u)
                    hi+=min(f,z-u)
                    # Independently enumerate supported inside counts, then subtract.
                    counts=[j for j in range(u+1) if j<=f and u-j<=z-f]
                    inside={i+j for i in inside for j in counts}
                low=min(low,lo)
                high=max(high,hi)
                size=sum(world[b][x] for b in possible[x])
                independent.update(min(n-k+1,size-i) for i in inside)
            assert {min(independent),max(independent)}=={min(n-k+1,i) for i in (low,high)}
            return len(independent)>1
        w={}
        for l,ids in audit.positions(lines).items():
            w[l,len(lines[l])-1]=F(1)
            for i in ids:
                w[l,i]=F(-1,len(ids))
        for l,i in w:
            if changes(key(lines[l][i])):
                slots.add((p,l,i))
        if not any(q==p for q,l,i in slots):
            continue
        # Sufficient page witness. Move any slot including an unscored one,
        # or swap on the page. Scale away count of lines and denominator.
        outside=Counter()
        for a,bag in world.items():
            outside.update(bag-local[p][a])
        @lru_cache(None)
        def g(r):
            return comb(n-r,k)
        def gap(move,diff):
            return sum(v*g(outside[x]+diff[x]) for t,v in w.items()
                       for x in [move.get(t,lines[t[0]][t[1]][0])])
        initial=gap({},Counter())
        positions=defaultdict(list)
        for l,row in enumerate(lines):
            for i,word in enumerate(row):
                positions[key(word)].append((l,i))
        def witness():
            for a,where in positions.items():
                if len(world[a])<2:
                    continue
                for t in where:
                    x=lines[t[0]][t[1]][0]
                    for s in where:
                        y=lines[s[0]][s[1]][0]
                        if x!=y and gap({t:y,s:x},Counter())!=initial:
                            return True
                    for y in world[a]-local[p][a]:
                        if x!=y and gap({t:y},Counter({x:1,y:-1}))!=initial:
                            return True
            return False
        if witness():
            witnessed.add(p)
    return slots,witnessed


def test():
    for words in product('ab',repeat=5):
        a,b,c,d,e=words
        pages={0:[[('j','t'),(a,'x'),(b,'y')]],1:[[(c,'x'),(d,'x'),(e,'y')]],2:[[('a','k')]]}
        for k in (2,4):
            live,cert=feasible(pages,k)
            scores=defaultdict(set)
            gaps=defaultdict(set)
            for (i,j,l),(m,n) in product(permutations((a,c,d)),permutations((b,e))):
                for p,body,end,train in [(0,i,m,[j,l,n,'a']),(1,l,n,['j',i,m,'a'])]:
                    s,t=[comb(4-train.count(z),k) for z in (body,end)]
                    scores[p,0,1].add(s)
                    scores[p,0,2].add(t)
                    gaps[p].add(t-s)
            assert live=={i for i,q in scores.items() if len(q)>1}
            assert cert<={i for i,q in gaps.items() if len(q)>1}<={p for p,l,i in live}
    print('64 mobility enumerations passed')


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit(2)
    if sys.argv[1]=='invented':
        test()
    elif sys.argv[1]=='common':
        _,pages,info=pos.load()
        assert (len(pages),info['shared_lines'],info['shared_tokens'])==(139,1192,13242)
        slots,cert=feasible(pages,3000)
        print('movable scores, pages lower, pages upper',len(slots),len(cert),len({p for p,l,i in slots}))
    else:
        raise SystemExit(2)
