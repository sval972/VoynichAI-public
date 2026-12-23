"""Exhaustive short synthetic breaks. No project inputs."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from itertools import product
import fragment_price as f
import fragment_price_check as a
import free_hull_limits as limits


def split(tape,bits):
    cuts=[0]+[i+1 for i,b in enumerate(bits) if b]+[len(tape)]
    return tuple(tape[l:r] for l,r in zip(cuts,cuts[1:]))


def run():
    states=checks=0
    for n in range(1,5):
        masks=list(product((0,1),repeat=n-1))
        for tape in map(bytes,product((0,1),repeat=n)):
            for observed in masks:
                words=split(tape,observed)
                instances={}
                for source in masks:
                    units=split(tape,source)
                    c=sum(s==0 and o==1 for o,s in zip(observed,source))
                    for exception in product((0,1),repeat=len(units)):
                        states+=1
                        k=len({t for t,z in zip(units,exception) if not z})
                        key=k,sum(exception),c
                        instances[key]=min(len(units),instances.get(key,n+1))
                for prices in ([-3,5,-2,7][:n],[3,-4,5,1][:n],[0]*n,[5]*n):
                    for (k,b,c),u in instances.items():
                        r=f.raw(words,k,prices,2,b,c)
                        assert max(a.verify(words,k,prices,2,b,c,*r))<=u
                        checks+=1
    brute=0
    for n in range(1,6):
        for p in product((-2,0,4),repeat=n):
            for masks in [(0,)*(n-1),tuple(i%2 for i in range(n-1))]:
                words=split(bytes(n),masks)
                for edge in (True,False):
                    for q in (1,2,3):
                        x=f.extra(words,p,2,q,edge)
                        assert x==a.extra(words,p,2,q,edge)
                        if not edge:
                            assert x==f.discounts(words,p,2,q,0)[0]
                        brute+=1
    assert f.extra([b'aaaaa'],[-4,8,1,8,-4],1,2,True)<f.extra([b'aaaaa'],[-4,8,1,8,-4],1,2)
    # One exceptional piece, four internal breaks. N=5, U=1.
    case=[b'a',b'b',b'c',b'd',b'e']
    assert max(f.raw(case,0,[1]*5,1,1,4))==1
    assert max(f.raw(case,0,[1]*5,1,1,0))>1
    # Independent maxima can lose either way at the same prices.
    for words,k,b,c in [([b'a']*4,1,1,1),([b'ab']*8,1,1,0)]:
        print('comparison',f.raw(words,k,[2]*sum(map(len,words)),1,b,c))
    print('break cases, verified inequalities, interval checks',states,checks,brute,limits.check())


if __name__=='__main__':
    assert __debug__
    stop=limits.start()
    run()
    stop.set()
