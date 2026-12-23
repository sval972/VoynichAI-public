"""Earlier-parent trees in preorder and the independent law with their edge marginals."""
from functools import lru_cache
from math import comb, exp, fsum, log


@lru_cache(maxsize=None)
def shapes(size):
    """Number of preorder trees on a positive number of labeled positions."""
    if size < 1:
        raise ValueError("empty tree")
    return comb(2*(size-1),size-1)//size


@lru_cache(maxsize=256)
def edge_counts(size):
    """Count each parent assignment among all trees, using integer outside counts."""
    total=shapes(size)
    outside={(0,size):1}
    counts=[[0]*child for child in range(size)]
    for width in range(size,1,-1):
        for left in range(size-width+1):
            end=left+width
            contexts=outside.get((left,end),0)
            if not contexts:
                continue
            for child in range(left+1,end):
                first=shapes(child-left)
                last=shapes(end-child)
                counts[child][left]+=contexts*first*last
                for interval,ways in (((left,child),last),((child,end),first)):
                    outside[interval]=outside.get(interval,0)+contexts*ways
    assert all(sum(row)==total for row in counts[1:])
    return tuple(map(tuple,counts))


def choose(weights,rng):
    """Exact categorical sampling for nonnegative integer weights."""
    ticket=rng.randrange(sum(weights))
    for index,weight in enumerate(weights):
        if ticket<weight:
            return index
        ticket-=weight
    raise AssertionError("invalid categorical weights")


def sample_parents(size,coherent,rng):
    counts=edge_counts(size)
    if not coherent:
        return (-1,*(choose(row,rng) for row in counts[1:]))
    parents=[-1]*size
    intervals=[(0,size)]
    while intervals:
        left,end=intervals.pop()
        if end-left<2:
            continue
        weights=[shapes(k-left)*shapes(end-k) for k in range(left+1,end)]
        child=left+1+choose(weights,rng)
        parents[child]=left
        intervals.extend(((left,child),(child,end)))
    assert all(0<=p<i for i,p in enumerate(parents) if i)
    return tuple(parents)


def logsum(terms):
    largest=max(terms)
    return largest+log(fsum(exp(t-largest) for t in terms))


def log_factors(rows,audit=False):
    """Log likelihood ratios to the same base sequence, integrated over parents.

    rows[j][i] is log P(word j | parent i, past)/P_base(word j | past).
    The base can depend on the full observed prefix and remaining page stock.
    """
    n=len(rows)
    assert n and all(len(row)==i for i,row in enumerate(rows))
    marginal=edge_counts(n)
    log_total=log(shapes(n))
    independent=fsum(logsum([log(w)-log_total+x for w,x in zip(marginal[j],rows[j]) if w])
                     for j in range(1,n))
    if audit:
        # Unnormalized subtree sums, traversed by right endpoint.
        inside={}
        for end in range(1,n+1):
            inside[end-1,end]=0.
            for left in range(end-2,-1,-1):
                inside[left,end]=logsum([inside[left,k]+rows[k][left]+inside[k,end]
                                         for k in range(left+1,end)])
        tree=inside[0,n]-log_total
    else:
        # Normalize each subtree by its own Catalan count.
        normalized={(i,i+1):0. for i in range(n)}
        for width in range(2,n+1):
            for left in range(n-width+1):
                end=left+width
                normalized[left,end]=logsum([log(shapes(k-left)*shapes(end-k)/shapes(width))
                    +normalized[left,k]+rows[k][left]+normalized[k,end] for k in range(left+1,end)])
        tree=normalized[0,n]
    return tree,independent
