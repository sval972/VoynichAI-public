"""S. Integer artificial widths, no real measurement or lookup."""
from itertools import product
from collections import Counter

def feasible(line,ranges,lengths,slack=0,shared=False):
    out=set()
    for k in range(1,len(line)):
        sides=(line[:k],line[k:])
        if shared:
            points={(0,0)}
            for a in set(line):
                l,r=(s.count(a) for s in sides)
                points={(i+l*x,j+r*x) for i,j in points for x in range(ranges[a][0],ranges[a][1]+1)
                    if i+l*x<=lengths[0] and j+r*x<=lengths[1]}
            if any(all(0<=u-v<=slack for u,v in zip(lengths,z)) for z in points):out.add(k)
        elif all(sum(ranges[a][0] for a in s)<=t<=sum(ranges[a][1] for a in s)+slack
                 for s,t in zip(sides,lengths)):out.add(k)
    return out

def lookup(line,ranges,slack,shared):
    grid={}
    for widths in product(*(range(ranges[a][0],ranges[a][1]+1) for a in line)):
        if shared and any(len({w for a,w in zip(line,widths) if a==x})>1 for x in line):continue
        for l,r in product(range(slack+1),repeat=2):
            for k in range(1,len(line)):
                grid.setdefault((l+sum(widths[:k]),r+sum(widths[k:])),set()).add(k)
    return grid

def test():
    checks=0
    for n in range(2,6):
        for line in product('ab',repeat=n):
            for ranges in ({'a':(1,2),'b':(2,3)},{'a':(1,1),'b':(3,3)}):
                for slack in (0,1):
                    for shared in (False,True):
                        ref=lookup(line,ranges,slack,shared)
                        for lengths in product(range(3*n+slack+1),repeat=2):
                            z=feasible(line,ranges,lengths,slack,shared)
                            assert z==ref.get(lengths,set())
                            checks+=1
    print('small instances',checks)
    for line,ranges,u in [('aaaaaa',{'a':(1,2)},(4,4)),('ababab',{'a':(1,2),'b':(3,4)},(6,8)),
                         ('baaaa',{'a':(1,1),'b':(5,5)},(5,4)),('aaaaaa',{'a':(1,1)},(4,4))]:
        print(line,u,[(s,sorted(feasible(line,ranges,u,s)),sorted(feasible(line,ranges,u,s,True))) for s in (0,1,2)])
if __name__=='__main__':test()
