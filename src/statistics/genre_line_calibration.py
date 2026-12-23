"""Within-language calibration using anonymous patterns of within-line word recurrence."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from src.statistics.position_key_power import locations


def word_mask(words,audit):
    pairs=list(combinations(range(len(words)),2))
    if audit:
        positions={}
        for i,w in enumerate(words):
            positions.setdefault(w,[]).append(i)
        linked={p for indices in positions.values() for p in combinations(indices,2)}
        return sum(1<<i for i,p in enumerate(pairs) if p in linked)
    return sum(1<<i for i,(a,b) in enumerate(pairs) if words[a]==words[b])


@lru_cache(maxsize=65536)
def multiplicities(n,mask,audit):
    if audit:
        # Each member of a size-k equality class has degree k-1.
        sizes=[1]*n
        for i,(a,b) in enumerate(combinations(range(n),2)):
            if (mask>>i)&1:
                sizes[a]+=1
                sizes[b]+=1
        counts=Counter(sizes)
        assert all(total%size==0 for size,total in counts.items())
        return tuple(sorted(size for size,total in counts.items() for _ in range(total//size)))
    representatives=list(range(n))
    for i,(a,b) in enumerate(combinations(range(n),2)):
        if mask & (1<<i):
            representatives[b]=representatives[a]
    return tuple(sorted(Counter(representatives).values()))


def histograms(shapes,audit):
    return {'ORDERED':Counter(shapes),'BAG':Counter(multiplicities(n,m,audit) for n,m in shapes)}


def impose(words,start,lengths,audit):
    p=start
    shapes=[]
    for n in lengths:
        row=words[p+1:p+1+n]
        assert len(row)==n
        shapes.append((n,word_mask(row,audit)))
        p+=n+1
    return shapes


def distance(a,b,audit):
    assert a.total()==b.total()
    if audit:
        total=sum(abs(a[k]-b[k]) for k in a.keys()|b.keys())
        assert total%2==0
        return total//2
    return a.total()-sum((a&b).values())


def mean(values):
    return Fraction(sum(values),len(values))


def matrix_result(labels,dist,n):
    books=('MED','GEN','EXO')
    ix={name:[i for i,label in enumerate(labels) if label==name] for name in books}
    if any(len(ids)<2 for ids in ix.values()):
        return dict(status="INSUFFICIENT",counts={k:len(v) for k,v in ix.items()})
    correct=Counter()
    edges={}
    for i,label in enumerate(labels):
        if label not in ix:
            continue
        # Exclude the whole biblical query book; a medical query holds out its sample.
        candidates=[b for b in ('GEN','EXO') if b!=label]
        bible=mean([mean([dist[i][j] for j in ix[b]]) for b in candidates])
        medical=mean([dist[i][j] for j in ix['MED'] if j!=i])
        margin=bible-medical if label=='MED' else medical-bible
        correct[label]+=int(margin>0)
        edges[str(i)]=[margin.numerator,margin.denominator]
    between=[dist[i][j] for i in ix['MED'] for b in ('GEN','EXO') for j in ix[b]]
    control=[dist[i][j] for b in books for i,j in combinations(ix[b],2)]
    bible_across=[dist[i][j] for i in ix['GEN'] for j in ix['EXO']]
    target=labels.index('MANUSCRIPT')
    native={b:[dist[target][i] for i in ix[b]] for b in books}
    gap=min(v for values in native.values() for v in values)-max(between+bible_across+control)
    counts={b:len(ix[b]) for b in books}
    return dict(status="ASSESSED",counts=counts,correct={b:correct[b] for b in books},margins=edges,
                work_recognizable=all(3*correct[b]>=2*counts[b] for b in books),
                cross_medical_bible=[min(between),max(between)],cross_biblical_books=[min(bible_across),max(bible_across)],
                within_work=[min(control),max(control)],native=native,native_excess=gap,
                native_exceeds_envelope=gap>.05*n)


def assess(native,streams,audit):
    lengths=[n for n,_,_ in native]
    assert all(m==other for n,m,other in native)
    required=sum(n+1 for n in lengths)
    cats=[histograms([(n,m) for n,m,_ in native],audit)]
    labels=['MANUSCRIPT']
    starts={}
    for name,words in streams.items():
        starts[name]=locations(len(words),required)
        for pos in starts[name]:
            cats.append(histograms(impose(words,pos,lengths,audit),audit))
            labels.append(name)
    data={}
    for use in ('ORDERED','BAG'):
        matrix=[[distance(a[use],b[use],audit) for b in cats] for a in cats]
        data[use]=dict(matrix=matrix,decision=matrix_result(labels,matrix,len(native)))
    return dict(lines=len(native),labels=labels,starts=starts,modes=data)
