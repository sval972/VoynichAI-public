"""Finite invented matching and index counterexamples. No inputs."""
from itertools import permutations,product


def shape(x):
    def order(y):
        d={}
        return tuple(d.setdefault(v,len(d)) for v in y)
    return min(order(x),order(x[::-1]))


def full(roster,banned=None):
    holders={}
    def add(i,used):
        for v in roster[i]:
            if v in used or (i,v)==banned:continue
            used.add(v)
            if v not in holders or add(holders[v],used):
                holders[v]=i
                return True
        return False
    return all(add(i,set()) for i in range(len(roster)))


def forced(roster):
    if not full(roster):return None
    return {(i,v) for i,r in enumerate(roster) for v in r if not full(roster,(i,v))}


def brute(roster,m):
    legal=[set(enumerate(q)) for q in permutations(range(m),len(roster))
           if all(v in roster[i] for i,v in enumerate(q))]
    return set.intersection(*legal) if legal else None


def compatible(words,captured):
    return [{j for j,w in enumerate(words) if shape(w)==shape(r)} for r in captured]


def actual(words,seen,key,assignment):
    mapped=[tuple(key[i] for i in words[j]) for j in assignment]
    return (len(set(key))==len(key) and len(set(assignment))==len(seen)
            and all(x==y or x[::-1]==y for x,y in zip(mapped,seen,strict=True)))


def main():
    count=0
    for n,m in ((1,3),(2,3),(3,3),(3,4),(4,3)):
        for bits in product((0,1),repeat=n*m):
            r=[{j for j in range(m) if bits[i*m+j]} for i in range(n)]
            assert forced(r)==brute(r,m)
            count+=1
    # Full slot permutation after panel-specific bijection.
    key=(0,1,2)
    swap=(1,0,2)
    fixed=[(2,)*k for k in range(1,29)]
    entries=[(0,1,0),(1,0,1)]+fixed
    order=list(range(30))
    other=[1,0]+order[2:]
    assert actual(entries,entries,key,order) and actual(entries,entries,swap,other)
    # Changing orientation alone creates ambiguity, even with a supplied alphabet.
    entries=[(0,0,1),(1,0,0)]+fixed
    assert actual(entries,entries,key,order) and actual(entries,entries,key,other)
    # Distinct patterns, all length six. Eight independent panel maps and omissions.
    bank=sorted({shape(x) for x in product(range(3),repeat=6)})[:30]
    assert len(bank)==30
    for j in range(8):
        perm=tuple((i+j)%3 for i in key)
        assignment=[i for i in order[::-1] if (i+j)%4]
        seen=[]
        for i in assignment:
            encoded=tuple(perm[c] for c in bank[i])
            seen.append(encoded[::-1] if (i+j)%2 else encoded)
        assert actual(bank,seen,perm,assignment)
        assert forced(compatible(bank,seen))==set(enumerate(assignment))
        # The same observations survive a global reindexing with no fixed points.
        assert actual(bank[1:]+bank[:1],seen,perm,[(i-1)%30 for i in assignment])
    # Forced edges don't certify any simultaneous physical key.
    words=[(0,0),(0,1)]
    seen=[(0,0),(1,2)]
    assert forced(compatible(words,seen))=={(0,0),(1,1)}
    assert not any(actual(words,seen,p,q) for p in permutations(key) for q in permutations(range(2)))
    assert forced([{0,1},{1}])=={(0,0),(1,1)}
    print(count,"graphs, eight partial panels, two full-list ambiguities and a false relaxed fit verified")


if __name__=="__main__":
    main()
