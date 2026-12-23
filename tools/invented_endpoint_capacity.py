"""Published margins and inventions only. No file, roster or database adapter."""
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import invented_edge_width as envelope


def raw(gaps):
    possible = [i for i in range(1, len(gaps)-1) if all(gaps[i-1:i+2])]
    used = set()
    for i in possible:
        if i not in used:
            used.update((i, i+1))
    return len(possible), len(used)//2, sum(i%2 == 0 for i in possible)


def line(n):
    assert n >= 4
    return (True,)*(n-1)


def fringe(t):
    # Interior starts 5 through 4+t in one-based numbering. Neither end lost.
    b = (True,True,False)+(True,)*(t+2)+(False,)*(2-t%2)+(True,True)
    assert len(b)%2 and raw(b)==(t,(t+1)//2,(t+1)//2)
    return b


def contributing(strict, local):
    e,d,l = strict
    a,b,c = local
    assert 0 <= 2*d-e <= l and d <= b and l <= c
    # Maximal interior, SECOND and LAST counts before endpoint certification.
    return e-d+b-d, c, 2*d-e+c-l


def width(counts):
    return sum(x//2 for x in counts)


def slot_limit(strict,lines,words,largest):
    e,_,l = strict
    free = lines-l
    left = words-e-3*l
    limit = (largest*free-left)//(largest-3)
    # Independent feasible integer mixtures of threes and longer rows.
    assert limit == max(x for x in range(free+1)
                        if 4*(free-x) <= left-3*x <= largest*(free-x))
    return limit


def test():
    for n in range(4,51):
        e,d,p = raw(line(n))
        assert (e,d,p,2*d-e)==(n-3,(n-2)//2,e-d,int(n%2==0))
        assert p+1+(n%2==0)==n//2
    for n in range(3,13):
        for b in product((False,True), repeat=n-1):
            e,d,p = raw(b)
            a = sum(all(b[max(0,i-1):i+2]) for i in range(0,n-1,2))
            assert p<=d and a<=p+2
            if all(b) and not e:
                assert n==3 and a==1
    # Attain the role ceilings ignoring detailed side membership and unknown vetoes.
    for sizes,extra,strict,local in [
        ([10]*7+[11]*4+[13]*2,[],(101,54,13),(101,54,13)),
        ([12]*3+[11,13],[9]*9+[10]*3,(45,24,5),(156,84,17))]:
        rows = [line(n) for n in sizes]
        def margins():
            return tuple(map(sum,zip(*(raw(b)[:2]+(1,) for b in rows))))
        assert margins()==strict
        rows += list(map(fringe,extra))
        assert margins()==local
        counts = [0,0,0]
        for b in rows:
            for i in range(0,len(b),2):
                if all(b[max(0,i-1):i+2]):
                    counts[1 if i==0 else 2 if i+1==len(b) else 0]+=1
        assert tuple(counts)==contributing(strict,local)


def main():
    test()
    it = 101,54,13
    zl = 45,24,5
    assert slot_limit(it,88,683,14)==46
    assert slot_limit(zl,23,191,13)==10
    for name,s,m in [('IT',it,it),('ZL strict',zl,zl),('ZL local',zl,(156,84,17))]:
        i,a,b=contributing(s,m)
        print(name,'role ceiling',i,a,b,'N',i+a+b,'U',width((i,a,b)),
              'extra to 104',max(0,104-i-a-b),'additional SECOND to width 52',
              next(t for t in range(105) if width((i,a+t,b))>=52))
        print('disjoint, fixed interior, with endpoints')
        for u in (m[1]//2,i//2,width((i,a,b))):
            cells=envelope.boxes(u,2)
            lo,hi,k,_=max(cells)
            assert lo>max(h for _,h,j,_ in cells if j!=k)
            print(u,k,envelope.fmt(lo,hi))
    assert width((21,5+10,3))==18
    print('ZL strict incl possible extra',18,envelope.fmt(*max(envelope.boxes(18,2))[:2]))


if __name__=='__main__':
    assert __debug__
    main()
