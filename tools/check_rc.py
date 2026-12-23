from pathlib import Path
import sys,math
from statistics import pvariance
from itertools import product,combinations
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parent))
import rc_run as run
from rc_run import f,s,g,np
def small():
    E={'x':[(0,1),(0,2)],'y':[(3,5),(4,5)]}
    for tags in product([-1,0,1],repeat=6):
        w=[i for i,y in enumerate(tags) if y<0]
        z=s.bounds(E,tags);v=s.scalar(E,tags)
        assert v==s.direct(E,tags)
        sums=[]
        for opt in product(range(2),repeat=len(w)):
            y=list(tags)
            for i,a in zip(w,opt):y[i]=a
            sums.append((sum(opt),F(y[0]*2-y[1]-y[2]+y[3]+y[4]-2*y[5],4)))
        for k,(a,b) in enumerate(z):
            vals=[r for n,r in sums if n<=k]
            assert (F(a),F(b))==(min(vals),max(vals))
    assert s.bounds(E,[-1,0,-1,1,-1,0])==[['1/4','1/4'],['0','3/4'],['0','1'],['0','1']]
    assert s.info({},[]) is None and s.scalar(E,[-1]*6)==(-1,1,0,0)
    assert s.scalar(E,[1]*6)==(0,0,0,0)
    for signs,v in [([2,2,2,-1,-2,-3],F(13,72)),([3,0,-3],F(1,8))]:
        assert pvariance(F(sum(x*y for x,y in zip(z,signs)),6) for z in product([0,1],repeat=len(signs)))==v
def sites(freq):
    return [f.Site(i+10*a+100*h,5,'q'+str(h),'abcdefgh',a,(0,)*6,()) for a in (1,0) for h in range(3) for i in range(freq[a*3+h])]
def graph():
    for freq in product(range(3),repeat=6):
        S=sites(freq)
        E=f.edges(S,f.pools(S))
        assert g.site_capacity(S,E)[0]==min(sum(freq[:3]),sum(freq[3:]),sum(freq)-max(freq[i]+freq[i+3] for i in range(3)))
    S=sites((3,0,1,4,1,0))
    assert g.site_capacity(S,f.edges(S,f.pools(S)))[0]==2
    all_edges=list(combinations(range(5),2))
    for bits in product((0,1),repeat=10):
        E={e for b,e in zip(bits,all_edges) if b}
        M=g.maximum(E)
        cover=min(sum(m) for m in product((0,1),repeat=5) if all(m[i] or m[j] for i,j in E))
        assert M['n']==max(n for n in range(3) if any(len(set(sum(t,())))==2*n for t in combinations(E,n)))
        l,U=g.cover(E)
        assert l==len(U)==cover
def check():
    small();graph()
    S=sites((1,1,1,2,1,0))
    B=f.pools(S);E=f.edges(S,B)
    assert list(s.plan(E)[0].values()) and len(E['abcdefgh'])==6
    assert [s.plan(E)[0][i] for i in range(6)]==[2,2,2,-1,-2,-3]
    Z=np.array([-1,1,1,0,1,0],dtype='int8')
    z=s.permutations(S,B,E,Z,88,99)
    assert len(z['scores'])==99
    assert s.scalar(E,Z)==s.scalar(f.edges(S[::-1],f.pools(S[::-1])),Z[::-1])
    assert s.scalar(f.restrict(E,lambda i,j:S[i].h!='q0' and S[j].h!='q0'),Z)==(1,1,1,1)
    t=g.fixed(S,B,[x.y for x in S])
    assert t['joint']['all']==[6,3,1]
    # Complete scoring on invented rows, including empty restrictions and isolated singletons.
    import json
    rows=[dict(text=k,ihl=[None]*3,sheet='q'+str(j),cuts=[4] if j%2 else [])
          for k in ['abcdefgh','abcwxyab','aaaaaaab'] for j in range(6)]
    rows+=[dict(text='abcdefghx',ihl=[None]*3,sheet='q0',cuts=[])]
    S=f.sites(rows)
    B=f.pools(S);E=f.edges(S,B)
    for law in run.laws:json.dumps(s.simulate(S,B,s.clock(S,E),5,law),allow_nan=False)
    out=run.measure(rows,S,B,E,[x.y for x in S],[True]*len(rows))
    assert out['table']['main']['values'][0]=='1' and out['tests']['effect']
    json.dumps(out,allow_nan=False)
    print('729 unknown patterns, exact caps, 729 sheet tables, 1024 graphs, order, variance and omissions passed')
if __name__=='__main__':check()
