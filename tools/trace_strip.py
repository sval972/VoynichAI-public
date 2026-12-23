"""Artificial one-dimensional strips. No IO, real data, alignment or calibration."""
from itertools import product

def components(strip):
    on=[i for i,b in enumerate(strip) if b]
    return [(i,j+1) for i,j in zip([i for i in on if i-1 not in on],
                                    [j for j in on if j+1 not in on],strict=True)]

def locate(strip,target,anchors,box=None):
    # Exact widths of visible groups. A unique outside marker anchors a search band.
    # The inherited alternative ranks the same candidate pairs by endpoint proximity.
    L,R=anchors
    spans=components(strip)
    candidates=[(a,b) for a,b in zip(spans,spans[1:]) if L<=a[0] and b[1]<=R
                and (a[1]-a[0],b[1]-b[0])==target]
    if box and candidates:
        def cost(pair):return abs(pair[0][1]-box[0])+abs(pair[1][0]-box[1])
        best=min(map(cost,candidates))
        candidates=[p for p in candidates if cost(p)==best]
    return candidates[0] if len(candidates)==1 else None

def strip(widths,gaps):
    assert len(widths)==len(gaps)+1
    return tuple(int(k) for k in ''.join('1'*w+'0'*g for w,g in zip(widths,[*gaps,0])))

def orientations():
    # First two components are the intended location. Both identical neighbors are plausible.
    d={'left':0,'right':0,'tied':0,'unanchored':0,'bracketed':0}
    for gaps in product(range(1,5),repeat=2):
        s=strip([2,2,2],gaps)
        span=components(s)
        assert locate(s,(2,2),(0,len(s))) is None
        d['unanchored']+=1
        left,right=span[:2],span[1:]
        assert locate(s,(2,2),(0,left[1][1]))==tuple(left)
        d['bracketed']+=1
        # Move both inherited hints along the strip one column at a time.
        for dx in range(7):
            p=locate(s,(2,2),(0,len(s)),(left[0][1]+dx,left[1][0]+dx))
            key='tied' if p is None else 'left' if p==tuple(left) else 'right'
            if key=='right':assert p==tuple(right)
            d[key]+=1
    return d

def main():
    s=strip([3,2,4,2],[1,1,3])
    spans=components(s)
    assert locate(s,(2,4),(0,len(s)))==tuple(spans[1:3])
    r=strip([2,2,2],[1,4])
    assert locate(r,(2,2),(0,len(r))) is None
    first=locate(r,(2,2),(0,len(r)),(2,3))
    second=locate(r,(2,2),(0,len(r)),(5,9))
    assert first[1][0]-first[0][1]==1 and second[1][0]-second[0][1]==4
    # Same literal tape and same segment count, yet internal cuts have no overlap.
    a=('ab','cd','e')
    b=('a','bc','de')
    cuts=lambda z:{len(''.join(z[:i])) for i in range(1,len(z))}
    assert ''.join(a)==''.join(b) and len(a)==len(b) and cuts(a).isdisjoint(cuts(b))
    # Six touching columns, both widths in [2,4]. Three possible seams remain.
    t=strip([3,3],[0])
    assert [i for i in range(2,5) if strip([i,6-i],[0])==t]==[2,3,4]
    assert locate(t,(3,3),(0,6),(3,3)) is None
    # Same observed pixels support either a touching pair or one object.
    assert strip([6],[])==t
    print(orientations())
    print('PASS unique anchor case, shifted prior, identical candidates, compensating cuts and merged support')
if __name__=='__main__':
    assert __debug__
    main()
