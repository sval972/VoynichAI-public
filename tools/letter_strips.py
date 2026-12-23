"""P. Invented arrays only. No file reader, rendering, training or randomness."""
from itertools import product
from fractions import Fraction as Q

def strip(express):
    # Four identical blocks with the same three blank lanes. Obstacles lie above the writing strip.
    x=[[0]*29 for _ in range(7)]
    for t in (0,8,16,24):
        for j in range(t,t+5):x[4][j]=1
    for i in express:
        for k in range(1,4):
            for j in range(5+8*i,8+8*i):x[k][j]=2
    return x

def possible(feature,units):
    classes={}
    for x,truth in units:classes.setdefault(feature(x),set()).add(truth)
    return len(classes),sum(len(s)==1 for s in classes.values())
def test():
    cases=[]
    for mask in product((0,1),repeat=3):
        obstacles=tuple(j for j,b in enumerate(mask) if b)
        cases.append((strip(obstacles),obstacles))
    def bands(y,known):
        return tuple(t for t in known if y[3][6+8*t])
    for k in range(4):
        resolved=possible(lambda x:bands(x,range(k)),cases)
        assert resolved==(2**k,8 if k==3 else 0)
        print(k,'visible lanes, best exact set',Q(resolved[0],8),'certain classifications',resolved[1])
    assert possible(lambda x:tuple(x[4]),cases)==(1,0)
    # Repeated identical blocks. Crop around either of the first two internal lanes.
    a=strip([0]);b=strip([1])
    assert [r[:13] for r in a]==[r[8:21] for r in b]
    assert (5+8*0,5+8*1)==(5,13)
    # Equal ink projection in an 8-letter row with lengths 1,4,1,2, gaps at 1,5,6.
    starts=[0,8,16,24];widths=[1,4,1,2]
    assert [sum(widths[:i]) for i in (1,2,3)]==[1,5,6]
    assert [round((i-1)*8/29) for i in (7,15,23)]==[2,4,6]
    # For fair independent anchors on the two sides of one word, tie rate.
    assert sum(i==j for i,j in product((1,5),repeat=2))==2
    for p in [Q(1),Q(4,5),Q(1,2)]:
        print('143 hypothetical units at retention',p,'both',143*p*p,'range',
              (143*max(0,2*p-1),143*p))
if __name__=='__main__':test()
