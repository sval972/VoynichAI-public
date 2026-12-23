"""Certify token exceptions needed to erase repeated phrases under arbitrary word renaming."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations
from math import ceil
import heapq
from src.statistics import ending_agreement as reader
from src.statistics.position_key_power import Token,locations,sort_key
from src.statistics.phrase_edge_rewiring import common_lines

EVENT_CAP=120000


def historical(raw,name,owned):
    stream=[]
    seen=set()
    drops=Counter()
    for i,(comments,rows) in enumerate(reader.sentences(raw)):
        sid,=[s[12:] for s in comments if s.startswith("# sent_id = ")]
        assert sid not in seen
        seen.add(sid)
        ts,removed=reader.eligible(rows)
        stream.extend(Token(r[1],i,r[0]) for r in ts)
        drops.update(r[2] for r in removed)
    if not owned:
        assert (len(seen),len(stream))==reader.COUNTS[name]
    return stream,dict(sentences=len(seen),tokens=len(stream),drops=dict(drops))


def roster(books):
    keys=sorted(common_lines(books),key=lambda k:tuple(sort_key(s) for s in k))
    return {v:[(k,len(rows[k])) for k in keys] for v,rows in books.items()}


def native_windows(rows,layout):
    out=[]
    offset=0
    for k,n in layout:
        for j in range(n-2):
            out.append((k[0],offset+j,tuple(rows[k][j:j+3])))
        offset+=n
    return out


def sample_windows(stream,start,layout):
    out=[]
    offset=start
    dropped=0
    for (g,p,k),n in layout:
        offset+=1
        for j in range(offset,offset+n-2):
            a,b,c=stream[j:j+3]
            if a.sentence==c.sentence and b.index==a.index+1 and c.index==b.index+1:
                out.append((g,j,(a.word,b.word,c.word)))
            else:
                dropped+=1
        offset+=n
    return out,offset,dropped


def count(windows,changes=(),cipher=False):
    changed=set(changes)
    dictionary={}
    per_group=defaultdict(Counter)
    for g,start,words in windows:
        keys=[]
        for j,w in enumerate(words,start):
            label=dictionary.setdefault(w,len(dictionary)) if cipher else w
            keys.append(("one_use",j) if j in changed else label)
        if len(set(keys))==3:
            per_group[g][tuple(keys)]+=1
    total=Counter()
    result=0
    for bag in per_group.values():
        result+=sum(n*total[t] for t,n in bag.items())
        total.update(bag)
    return result


def collisions(windows):
    index=defaultdict(lambda:defaultdict(list))
    for g,start,words in windows:
        if len(set(words))==3:
            index[words][g].append(start)
    pairs=[]
    for words,by_group in sorted(index.items()):
        for g,h in combinations(sorted(by_group),2):
            for a in by_group[g]:
                for b in by_group[h]:
                    pairs.append((a,a+1,a+2,b,b+1,b+2))
    return pairs


def bounds(edges,target):
    if len(edges)<=target:
        return dict(lower=0,upper=0,degree=0,packing=[],fractional="0",changed=[],survives=len(edges))
    incident=defaultdict(set)
    for i,event in enumerate(edges):
        assert len(set(event))==6
        for pos in event:
            incident[pos].add(i)
    degrees={pos:len(ids) for pos,ids in incident.items()}
    # Even if their incident sets never overlap, the k most-connected tokens must cover H-target events.
    degree=0
    covered=0
    for n in sorted(degrees.values(),reverse=True):
        degree+=1
        covered+=n
        if covered>=len(edges)-target:
            break
    best=[]
    orders=[range(len(edges)),sorted(range(len(edges)),key=lambda i:(sum(degrees[p] for p in edges[i]),i))]
    for order in orders:
        occupied=set()
        subset=[]
        for i in order:
            if not occupied.intersection(edges[i]):
                subset.append(i)
                occupied.update(edges[i])
        if len(subset)>len(best):
            best=subset
    weights=Counter(max(degrees[p] for p in edge) for edge in edges)
    fractional=sum((Fraction(n,d) for d,n in weights.items()),Fraction())-Fraction(target,min(weights))
    lower=max(degree,len(best)-target,ceil(fractional))
    remaining=set(range(len(edges)))
    heap=[(-n,p) for p,n in degrees.items()]
    heapq.heapify(heap)
    changed=[]
    while len(remaining)>target:
        minus,p=heapq.heappop(heap)
        active=incident[p]&remaining
        if len(active)!=-minus:
            heapq.heappush(heap,(-len(active),p))
            continue
        assert active
        changed.append(p)
        remaining.difference_update(active)
    assert lower<=len(changed)
    return dict(lower=lower,upper=len(changed),degree=degree,packing=[edges[i] for i in best],fractional=str(fractional),
                changed=changed,survives=len(remaining))


def assess(windows,target,retained,audit):
    before=count(windows)
    if before>EVENT_CAP:
        return dict(status="CENSORED",before=before,opportunities=len(windows))
    edges=collisions(windows)
    assert len(edges)==before
    cert=bounds(edges,target)
    after=count(windows,cert["changed"],cipher=audit)
    assert after==cert["survives"] and after<=target
    if audit:
        assert count(windows,cipher=True)==before
        packing=[p for edge in cert["packing"] for p in edge]
        assert len(packing)==len(set(packing))
        assert set(cert["packing"]).issubset(set(edges))
        assert sum(not set(edge).intersection(cert["changed"]) for edge in edges)==after
    return dict(status="BOUNDED",before=before,after=after,opportunities=len(windows),retained=retained,
                lower_fraction=cert["lower"]/retained,upper_fraction=cert["upper"]/retained,certificate=cert)


def decision(panels):
    valid=[p for p in panels if p["status"]=="BOUNDED"]
    n=len(panels)
    fixed=sum(p["certificate"]["lower"]>0 for p in valid)
    material=sum(p["lower_fraction"]>.005 for p in valid)
    easy=sum(p["upper_fraction"]<=.005 for p in valid)
    status="INSUFFICIENT" if len(valid)<8 else "OVER_HALF_PERCENT_REQUIRED" if material>=.75*n else "HALF_PERCENT_SUFFICES" if easy>=.75*n else "MIXED"
    return dict(status=status,samples=n,bounded=len(valid),fixed_excluded=fixed,material_required=material,half_percent_suffices=easy,
                values=[[p["before"],p["certificate"]["lower"],p["certificate"]["upper"],p["retained"]] for p in valid])
