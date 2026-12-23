"""Fixed conditional profile sharing across verified recorded line links."""

from itertools import accumulate, pairwise
from math import exp, fsum, log, log1p


def chains(rows, edges, audit=False):
    """Partition rows using only direct continuations or directly linked marks."""
    assert len(rows)==len({r['locus'] for r in rows})
    by_locus = {r['locus']:r for r in rows}
    successors, predecessors, dispositions = {}, {}, {}
    for locus in sorted(by_locus):
        r = by_locus[locus]
        edge = edges.get(locus)
        if edge is None:
            dispositions[locus] = 'NO_EDGE_RECORD'
            continue
        assert (edge['page'],edge['group'])==(r['page'],r['group'])
        nxt, reason, eligible = (edge[k] for k in ('next_locus','reason','eligible'))
        if nxt is None:
            assert reason=='no_eligible_consecutive_next' and eligible is False
            dispositions[locus] = 'GAP'
            continue
        assert (reason is None and eligible is True or reason=='paragraph_boundary' and eligible is False)
        page,position = locus.rsplit('.',1)
        next_page,next_position = nxt.rsplit('.',1)
        assert page==next_page==r['page'] and int(next_position)==int(position)+1
        if nxt not in by_locus:
            dispositions[locus] = 'SUCCESSOR_OUTSIDE_FRAME'
            continue
        s = by_locus[nxt]
        assert (s['page'],s['group'],s['fold'])==(r['page'],r['group'],r['fold'])
        assert r['source_index']<s['source_index'] and nxt not in predecessors
        successors[locus] = nxt
        predecessors[nxt] = locus
        dispositions[locus] = 'MARK' if reason else 'CONTINUE'
    paths = []
    if audit:
        for end in sorted(set(by_locus)-successors.keys()):
            path = [end]
            while path[-1] in predecessors:
                path.append(predecessors[path[-1]])
            paths.append(tuple(reversed(path)))
    else:
        for start in sorted(set(by_locus)-predecessors.keys()):
            path = [start]
            while path[-1] in successors:
                path.append(successors[path[-1]])
            paths.append(tuple(path))
    used = [locus for path in paths for locus in path]
    assert len(used)==len(by_locus) and set(used)==by_locus.keys()
    return sorted(paths),dispositions


def sizes_from_marks(path, dispositions):
    cuts = [0,*[i+1 for i,locus in enumerate(path[:-1]) if dispositions[locus]=='MARK'],len(path)]
    return tuple(b-a for a,b in zip(cuts[:-1],cuts[1:],strict=True))


def rotations(sizes):
    return sorted({sizes[i:]+sizes[:i] for i in range(len(sizes))})


def placement_changes(active, partitions):
    """Whether any consecutive informative lines change their segment relation."""
    comparisons = list(pairwise(active))
    patterns = set()
    for sizes in partitions:
        cuts = list(accumulate(sizes[:-1]))
        patterns.add(tuple(any(a<cut<=b for cut in cuts) for a,b in comparisons))
    return len(patterns)>1


def binary_mix(priors, scores, audit):
    a,b = (p+s for p,s in zip(priors,scores,strict=True))
    if audit:
        return max(a,b)+log1p(exp(-abs(a-b)))
    top = max(a,b)
    return top+log(exp(a-top)+exp(b-top))


def segment_score(lines, priors, audit):
    totals = tuple(fsum(column) for column in zip(*lines,strict=True))
    return binary_mix(priors,totals,audit)


def partition_score(lines, sizes, priors, audit):
    assert sum(sizes)==len(lines) and all(n>0 for n in sizes)
    start = 0
    segments = []
    for length in sizes:
        segments.append(segment_score(lines[start:start+length],priors,audit))
        start += length
    return fsum(segments)


def scores(lines, sizes, prior, audit=False):
    """Complete-chain log densities relative to the common independent line law."""
    assert 0<prior<1 and lines
    priors = (log(prior),log(1-prior))
    factors = []
    for row in lines:
        marginal = binary_mix(priors,row,audit)
        factors.append(tuple(x-marginal for x in row))
    scores_by_rotation = [(parts,partition_score(factors,parts,priors,audit)) for parts in rotations(sizes)]
    marked = dict(scores_by_rotation)[sizes]
    maximum = max(x for _,x in scores_by_rotation)
    shifted = maximum+log(fsum(exp(x-maximum) for _,x in scores_by_rotation)/len(scores_by_rotation))
    shared = segment_score(factors,priors,audit)
    return dict(MARKED=marked,SHIFT=shifted,SHARED=shared),scores_by_rotation
