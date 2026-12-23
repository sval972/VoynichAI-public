"""E2425 geometry only, no word or drawing score. Exact balanced interval packing."""
import sys,json
from collections import Counter,defaultdict
from itertools import product
from bisect import bisect_right
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ahead_draw as d,solo_frame as s
def pack(t):
    pos=[j for j,_ in t]
    assert pos==sorted(set(pos))
    memo=[{(0,0):()}]
    for i,(j,y) in enumerate(t):
        states=memo[-1].copy()
        for (a,b),v in memo[bisect_right(pos,j-3)].items():
            states[a+y,b+1-y]=v+((j,y),)
        memo.append(states)
    cap,w=max((min(k),v) for k,v in memo[-1].items())
    w=[x for y in (0,1) for x in [z for z in w if z[1]==y][:cap]]
    assert len({j+m for j,y in w for m in [-1,0,1]})==6*cap
    return cap,w
def earliest(t):
    # Independent solver. Minimum possible last center for each target pair of counts.
    z=[[],[]]
    for i,y in t:z[y].append(i)
    dp={(0,0):-100}
    for n in range(1,min(map(len,z))+1):
        for x,y in [(a,n) for a in range(n)]+[(n,b) for b in range(n+1)]:
            best=float('inf')
            for label,k in enumerate(((x-1,y),(x,y-1))):
                if k in dp:
                    j=next((j for j in z[label] if j>=dp[k]+3),float('inf'))
                    best=min(best,j)
            dp[x,y]=best
        if dp[n,n]==float('inf'):return n-1
    return min(map(len,z))
def test():
    for n in range(7):
        for x in product([-1,0,1],repeat=n):
            t=[(j,y) for j,y in enumerate(x) if y!=-1]
            best=0
            for use in product([0,1],repeat=len(t)):
                kept=[(j,y) for (j,y),a in zip(t,use) if a]
                if len({j+m for j,y in kept for m in [-1,0,1]})==3*len(kept):
                    best=max(best,min(sum(y==k for j,y in kept) for k in (0,1)))
            assert earliest(t)==pack(t)[0]==best
    assert pack([(1,0),(2,1),(5,0)])[0]==1
    print('1093 ternary sequences and greedy trap passed')
def solve(data):
    h=Counter()
    seen=set()
    q=set()
    count=sum(map(len,data.values()))
    for (page,zone,sheet),t in data.items():
        q.add(s.q(sheet))
        t.sort()
        n,w=pack(t)
        assert n==earliest(t)
        h[sheet]+=n
        K={(page,j+m) for j,y in w for m in [-1,0,1]}
        assert not K&seen
        seen.update(K)
    cap=sum(h.values())
    return dict(windows=count,pairs=cap,sheets=sum(x>0 for x in h.values()),by_sheet=h,
                after_removal={k:sum(n for sheet,n in h.items() if s.q(sheet)!=k) for k in q})
def main():
    d.a.verify(d.a.load('admission'))
    v,_,_=d.a.layout()
    t=d.locked()
    assert len(t)==sum(map(len,v.values()))
    idx={};lookup={}
    old=d.a.load('drawing')
    for w in s.V:
        z,u=d.calc(v[w],t)
        assert json.loads(json.dumps(z))==old[w]
        idx[w]=u
        lookup[w]={x.key:x for x in v[w]}
    l,r=idx.values()
    assert Counter(str(l[k])+'/'+str(r[k]) for k in l.keys()&r.keys())==old['common']
    out={}
    for w in (*s.V,'common'):
        data=[defaultdict(list),defaultdict(list)]
        taken={}
        view='IT' if w=='common' else w
        for k,(b,y) in idx[view].items():
            a=lookup[view][k]
            if w=='common':
                if r.get(k)!=(b,y):continue
                other=lookup['ZL'][k]
                assert a.sheet==other.sheet
                if a.zone!=other.zone:continue
            zone=a.page,a.zone,a.sheet
            for i in [-1,0,1]:
                assert taken.setdefault((a.page,a.number+i),zone)==zone
            data[0][zone].append((a.number,y))
            if b=='00':data[1][zone].append((a.number,y))
        out[w]=dict(all=solve(data[0]),clear=solve(data[1]))
        for k,z in out[w].items():print(w,k,z['windows'],z['pairs'],z['sheets'],min(z['after_removal'].values(),default=0))
    s.save('packed',out)
if __name__=='__main__':
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode):raise RuntimeError
    {'check':test,'count':main}[sys.argv[1]]()
