"""Invented coordinates only. No files, images, input text, learned thresholds or keys."""
from itertools import product
from collections import Counter


def nearest(starts, t, error=0, relative=False):
    # Find globally before demanding an interior winner. Don't snap to an eligible subset.
    if min(b-a for a,b in zip(starts,starts[1:])) <= 2*error:
        return None
    (best,k),(second,_) = sorted((abs(t-x),i) for i,x in enumerate(starts))[:2]
    if second-best <= (8 if relative else 4)*error or not 0<k<len(starts)-1:
        return None
    return k


def offset(upper_lengths, prefix_lengths):
    target = sum(w+1 for w in prefix_lengths)
    running = 0
    for i,w in enumerate(upper_lengths):
        running += w+1
        if running >= target:
            return i
    return min(len(prefix_lengths),len(upper_lengths)-1)


def choices(upper, lengths, prefix, lower_margin, t, error=0):
    # Only lower information before target, margin and target start are used.
    j = len(prefix)
    assert len(upper)==len(lengths) and j>=1 and lower_margin<t
    assert min(lengths+prefix)>0
    absolute = nearest(upper,t,error)
    relative = nearest(tuple(v-upper[0] for v in upper),t-lower_margin,error,True)
    return (absolute,j if j<len(upper)-1 else None,relative,offset(lengths,prefix))


def robustness():
    # Independent brute-force integer jitter. Check every certified choice, not converse.
    tested = 0
    for starts in ((0,5,14,20),(0,8,20,35),(0,20,40,60)):
        for t,relative in product(range(3,64), (False,True)):
            winner = nearest(starts,t,1,relative)
            if winner is None:
                continue
            tested += 1
            for *ds,dt,dm in product((-1,0,1),repeat=6):
                up = [v+d for v,d in zip(starts,ds)]
                target = t+dt+(up[0]-dm if relative else 0)
                assert all(abs(target-up[winner])<abs(target-u)
                           for j,u in enumerate(up) if j!=winner)
    assert tested
    # A 4-error gap can turn into an exact tie with one unit of error per start.
    assert nearest((0,10,20,30),13)==1
    assert nearest((0,10,20,30),13,1) is None
    assert nearest((0,9,19,30),14) is None
    assert nearest((0,10,20,30),15) is None
    assert nearest((0,10,20,30),1) is None
    # A missed word changes even a large-gap answer.
    assert nearest((0,10,20,36,60),21)==2 and nearest((0,10,36,60),21)==1
    return tested


def examples():
    upper = tuple(range(0,140,20))
    lengths = (4,)*7
    # Fixed third lower slot, with at least a fourth following. Prior starts m,m+30.
    def lower(m=20, advance=60, prefix=(2,4)):
        return choices(upper,lengths,prefix,m,m+advance,1)
    assert lower()==(4,2,3,1)
    assert lower(0)==(3,2,3,1)     # entire lower line shifted without changing spacing
    assert lower(40)==(5,2,3,1)
    assert lower(0,40)==(2,2,2,1)
    assert lower(0,40,(5,5))==(2,2,2,2)
    assert lower(prefix=(6,5))==(4,2,3,2)  # different symbol lengths, same physical spacing
    # Same margin and word count. Vary only gaps, or only ink widths.
    assert lower(0,2*(12+8)) == (2,2,2,1)
    assert lower(0,2*(12+18)) == lower(0,2*(22+8)) == (3,2,3,1)
    # Physical advances = width + gap. Same starts can come from different causes.
    assert 2*(12+18)==2*(22+8)==60
    assert offset(lengths,(4,4))==1  # inclusive boundary
    assert offset((1,1,1,1,1),(9,9))==2  # overrun, ordinal fallback
    assert offset((1,1),(9,9,9))==1   # clipped fallback
    # Translate both upper and lower by the same amount.
    assert choices(tuple(x+7 for x in upper),lengths,(2,4),27,87,1)==lower()
    assert len({lower(m)[0] for m in (0,20,40)})==3

    # Symbols here are invented equal-sized category IDs. Score separately after selection.
    # Several independent row-pair templates share column vocabulary within a block.
    # The sham has the same geometry and slots, but a different block index.
    hits = Counter()
    for block in range(1,7):
        upper_row = [(block,i) for i in range(7)]
        sham = [(block-1,i) for i in range(7)]
        for m in (0,20):
            a,o,r,c = lower(m)
            fixed = (block,(m+60)//20)
            assert fixed==upper_row[a]  # independent template and copying coincide
            for name,k in zip(("absolute","ordinal","relative","offset"),(a,o,r,c)):
                hits[name] += upper_row[k]==fixed
            hits["sham"] += sham[a]==fixed
            # A form repeated throughout a neighborhood creates ties for all explanations.
            constant = [0]*7
            assert len({constant[i] for i in (a,o,r,c)})==1
    assert hits == Counter(absolute=12,relative=6)
    # If both upper positions repeat, pure ordinal reuse also looks physical.
    a,o,r,c = lower()
    twin = list(range(7))
    twin[a] = twin[o]
    assert twin[o] == twin[a] and twin[o] not in (twin[r],twin[c])
    previous_lower = twin[o]
    assert previous_lower == twin[a]  # horizontal repeat alone can agree too
    # Pure ordinal recurrence, two dropped initial boxes on lower tape.
    # Physical starts stay fixed, but observed ordinal 3 is true ordinal 5.
    true_lower = (0,10,20,50,80,110,130)
    assert true_lower[4]==upper[a] and true_lower[2:5]==(20,50,80)
    assert a==4 and o==2
    # Conversely an injective ordinal template with intact addresses cannot
    # favor the physical alternative on a genuine discordance.
    unique = list(range(7))
    assert unique[a]!=unique[o]
    return dict(hits)


if __name__=="__main__":
    print("certified jitter cases",robustness(),"invented hits",examples())
