"""Two pinned published layout summaries only. No calls to a corpus or lexical inventory."""
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from hashlib import sha256
import json


def load(file, digest):
    buf = Path(file).read_bytes()
    assert sha256(buf).hexdigest() == digest
    return json.loads(buf)


def frame():
    base = load('results/preparation/phase1/herbal_geometry.json',
                'fa679a9803eb8eeb23de9208a671cb54038564ff86a8c559d26ac870f959852b')
    sheets = load('results/feasibility/allen_20261130/sheet_roster.json',
                  'e08ab6906a88fc81ec1ff9eed8f29282f8d53908ae17adfd0c631c5e9b867a0b')
    pairs = defaultdict(set)
    assert len(sheets['roster']) == 27
    for x in sheets['roster']:
        q = x['quire']
        if q > 8:
            continue
        a,b = sorted(x['leaves'])
        assert q<=7 and all((i-1)//8+1==q for i in (a,b)) and a+b==16*(q-1)+9
        pairs[q].add((a,b))
    pages = base['pages']
    assert len(pages)==80 and all(p['leaf']<=66 and p['split'] in ('train','validation')
                                 and p['shared_metadata'] for p in pages)
    assert all(tuple(sorted(p['sheet'])) in pairs[(p['leaf']-1)//8+1]
               for p in pages if len(p['sheet'])>1)
    return pages,pairs


def count(pages,pairs,mode,both):
    groups = defaultdict(lambda:defaultdict(set))
    sides = 0
    for p in pages:
        a,b=p["records"]
        i=p["leaf"]
        if i>56:
            continue
        assert a[0]=="IT" and b[0]=="ZL" and a[1:3]==b[1:3]
        if mode=="width" and min(a[4],b[4])<60:
            continue
        groups[(i-1)//8+1][i].add((p["side"],tuple(a[1:3]) if mode!="all" else ()))
        sides+=1
    sums = Counter()
    distribution = Counter()
    for q,leaves in sorted(groups.items()):
        strata = {i:{tag for _,tag in row if not both or {s for s,t in row if t==tag}=={"r","v"}}
                  for i,row in leaves.items()}
        u = sorted(i for i in strata if strata[i])
        mates = sorted((a,b) for a,b in pairs[q] if strata.get(a,set())&strata.get(b,set()))
        val = Counter(sides=sum(len(leaves[i]) for i in u),leaves=len(u),sheets=len(mates),
                      quires=int(bool(mates)))
        # Nested, arbitrary increasing spacing. Every equal-length rival must extend outside.
        outside = []
        for a,b in mates:
            same = strata[a]&strata[b]
            pool = {i for i in u if same&strata[i]}
            all_foils = {(i,j) for i,j in combinations(sorted(pool),2)
                         if (i,j) not in pairs[q] and j-i==b-a and strata[i]&strata[j]&same}
            anchored = {f for f in all_foils if set(f)&{a,b}}
            outside.append(sum(i<a or i>b for i in pool))
            assert len(anchored)<=2 and len(all_foils)<=outside[-1]
            val.update(offers=len(all_foils),anchored=len(anchored),with_anchor=int(bool(anchored)),
                       qualifying=int(len(all_foils)>=3),possible=int(outside[-1]>=3))
            distribution[len(all_foils)]+=1
        # Reconstruct by walking candidate gaps forward rather than filtering pairs.
        tested = []
        for a,b in mates:
            hits = []
            for i in u:
                j = i+b-a
                if j not in u or (i,j) in pairs[q]:
                    continue
                if set.intersection(*(strata[t] for t in (a,b,i,j))):
                    hits.append((i,j))
            tested.append(hits)
        assert sum(map(len,tested))==val['offers']
        assert sum(len(h)>=3 for h in tested)==val['qualifying']
        assert sum(bool(set(t)&set(f)) for t,h in zip(mates,tested) for f in h)==val['anchored']
        assert val['possible'] <= min(len(mates),max(0,(len(u)-3)//2))
        val['passing_quires']=int(val["qualifying"]>0)
        val['possible_quires']=int(val['possible']>0)
        if mode=="all" and not both:
            print("Q",q,"leaves, sheets, known-distance passes, monotone ceiling",
                  len(u),len(mates),val["qualifying"],val["possible"])
        sums.update(val)
    assert sums["sides"]<=sides
    print(mode,"both" if both else "either",dict(sums),"distance foil histogram",dict(distribution))


def matchings(points):
    if not points:
        yield ()
        return
    for j in range(1,len(points)):
        for rest in matchings(points[1:j]+points[j+1:]):
            yield ((points[0],points[j]),)+rest


def gaps(pairs):
    return tuple(sorted(b-a for a,b in pairs))


def tiny():
    cases=checks=0
    for m in range(1,5):
        for u in combinations(range(10),2*m):
            nested = tuple(zip(u[:m],reversed(u[m:])))
            all_m = list(matchings(u))
            assert [s for s in all_m if gaps(s)==gaps(nested)]==[nested]
            cases+=1
            checks+=len(all_m)
            for a,b in nested:
                alts = [(i,j) for i,j in combinations(u,2) if (i,j)!=(a,b) and j-i==b-a]
                assert len(alts)<=sum(i<a or i>b for i in u)
                assert all(sum(z in f for f in alts)<=1 for z in (a,b))
    # Non-nested: a crossing and a distinct matching have the same distances.
    u=tuple(range(6))
    alias=next((p,q) for p,q in combinations(matchings(u),2) if gaps(p)==gaps(q)
               and any(a<c<b<d for (a,b),(c,d) in combinations(p,2)))
    # Reuse leaves: a new set of pairs on the same permitted positions.
    assert gaps(((0,3),(1,2)))==gaps(((0,3),(0,1)))
    # Shared anchor comparisons have marginally fair signs, but both positive in 1/3.
    from itertools import permutations
    pairs=Counter((a>b,a>c) for a,b,c in permutations(range(3)))
    assert pairs[(True,True)]==2 and sum(v for (i,j),v in pairs.items() if i)==3
    print("tiny",cases,checks,alias)
    # Every subset of original nested pairs, including reversing the coordinate system.
    for ds in product((1,2,4),repeat=7):
        u=[0]
        for x in ds:
            u.append(u[-1]+x)
        for k in range(1,5):
            for sub in combinations(zip(u[:4],reversed(u[4:])),k):
                points=tuple(sorted(i for pair in sub for i in pair))
                assert sum(gaps(p)==gaps(sub) for p in matchings(points))==1
                assert gaps(tuple((-b,-a) for a,b in sub))==gaps(sub)


if __name__=="__main__":
    tiny()
    pages, pairs=frame()
    for mode in ("all","same","width"):
        for both in (False,True):
            count(pages,pairs,mode,both)
