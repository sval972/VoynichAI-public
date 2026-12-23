"""Estimate and bound a position-independent stochastic channel between sign profiles."""
from collections import Counter, defaultdict
import numpy as np
from scipy.optimize import linear_sum_assignment
from src.statistics import currier_key_ceiling as keys

PANELS = keys.PANELS
parent = keys.parent
projection = keys.projection
GRID = 100_000_000
TOLERANCE = 1e-8


def simplex_rows(values):
    ordered = np.sort(values, axis=1)[:, ::-1]
    shifts = (ordered.cumsum(axis=1)-1)/np.arange(1, values.shape[1]+1)
    last = (ordered > shifts).sum(axis=1)-1
    return np.maximum(values-shifts[np.arange(len(values)), last, None], 0)


def rational_rows(channel):
    scaled = channel/channel.sum(axis=1, keepdims=True)*GRID
    counts = np.floor(scaled).astype(np.int64)
    for i, row in enumerate(counts):
        remaining = GRID-int(row.sum())
        order = np.argsort(row-scaled[i], kind="stable")
        row[order[:remaining]] += 1
    assert (counts >= 0).all() and (counts.sum(axis=1) == GRID).all()
    return counts


def utility(pred, targets, weights):
    return float(np.sum(weights[:, None]*(2*pred*targets-pred**2)))


def channel(source, targets, weights, audit=False):
    """Maximize quadratic score over stochastic rows; a supporting plane bounds the optimum."""
    weights = weights/weights.sum()
    weighted = weights[:, None]*source
    gram = weighted.T@source
    cross = weighted.T@targets
    # A symmetric nonnegative Gram matrix has spectral radius at most its largest row sum.
    step = 1/gram.sum(axis=1).max()
    current = np.eye(source.shape[1])
    extrapolated = current.copy()
    for n in range(1, 601):
        grad = cross-gram@extrapolated
        proposal = simplex_rows(extrapolated+step*grad)
        extrapolated = proposal+(n-1)/(n+2)*(proposal-current)
        current = proposal
        if n%20 == 0:
            gradient = 2*(cross-gram@current)
            gap = float(np.sum(gradient.max(axis=1))-np.sum(gradient*current))
            if gap < 2e-5:
                break
    counts = rational_rows(current)
    matrix = counts/GRID
    pred = source@matrix
    value = utility(pred, targets, weights)
    grad = 2*(cross-gram@matrix)
    gap = float(grad.max(axis=1).sum()-(grad*matrix).sum())
    if audit:
        direct = 2*source.T@(weights[:, None]*(targets-pred))
        assert np.max(np.abs(grad-direct)) < 1e-10
        # The row-wise maximizing vertex simultaneously maximizes the tangent plane.
        vertex = np.eye(len(matrix))[direct.argmax(axis=1)]
        upper = value+float(np.sum(direct*(vertex-matrix)))
        assert abs(upper-(value+gap)) < 1e-9
        assert abs(value-(1-np.sum(weights*(1-2*(targets*pred).sum(axis=1)+(pred**2).sum(axis=1))))) < 1e-9
    assert gap >= -TOLERANCE
    return counts, value, value+max(0.,gap)+TOLERANCE, n


def permutation(source, target, weights):
    # The sum of squared predictions is constant across all permutations.
    matrix = source.T@(weights[:, None]*target)
    row, col = linear_sum_assignment(matrix, maximize=True)
    key = np.zeros_like(matrix)
    key[row, col] = 1
    return key


def study_group(sources, references, fit_counts, held_counts, audit):
    source = np.array(sources)
    same = np.array(references)
    held = np.array(held_counts)
    sizes = held.sum(axis=1)
    keep = sizes > 0
    weights = sizes[keep]/sizes.sum()
    targets = held[keep]/sizes[keep, None]
    fit_weights = np.asarray(fit_counts, dtype=float)
    fit_weights /= fit_weights.sum()
    fitted, _, fit_upper, fit_steps = channel(source, same, fit_weights, audit)
    fit_key = permutation(source, same, fit_weights)
    source = source[keep]
    held_key = permutation(source, targets, weights)
    best, lower, upper, steps = channel(source, targets, weights, audit)
    own = utility(same[keep], targets, weights)
    learned = utility(source@(fitted/GRID), targets, weights)
    learned_perm = utility(source@fit_key, targets, weights)
    oracle_perm = utility(source@held_key, targets, weights)
    assert max(oracle_perm, learned) <= upper+TOLERANCE
    return dict(count=int(sizes.sum()), scores=[own,oracle_perm,learned_perm,learned,lower,upper],
                fit_steps=fit_steps, held_steps=steps, fit_utility_upper=fit_upper,
                fitted_channel=fitted.tolist(), held_channel=best.tolist(),
                learned_permutation=fit_key.argmax(axis=1).tolist(),
                held_permutation=held_key.argmax(axis=1).tolist())


def solve(rows, alphabet, audit, checkpoint):
    k = len(alphabet)
    zero = np.zeros(k,dtype=np.int64)
    totals = defaultdict(lambda:zero.copy())
    groups = Counter()
    for entries in rows.values():
        for key, vec in entries.items():
            totals[key] += vec
            groups[key] += 1
    cells = sorted({key[1:] for key in totals})
    outcomes = {style:{} for style in "AB"}
    for group, held in sorted(rows.items()):
        local = {}
        for style, other in (("A","B"),("B","A")):
            full = sum(int(v.sum()) for key,v in held.items() if key[0]==style)
            if not full:
                continue
            sources, references, fit_counts, queries = [],[],[],[]
            for cell in cells:
                pair = [(x,*cell) for x in (style,other)]
                if any(groups[key]-int(key in held)<2 for key in pair):
                    continue
                vecs = [totals[key]-held.get(key,zero) for key in pair]
                sizes = [int(v.sum()) for v in vecs]
                if min(sizes)<20:
                    continue
                own, donor = [keys.probability(v,n,min(sizes),k) for v,n in zip(vecs,sizes)]
                references.append(own)
                sources.append(donor)
                fit_counts.append(sizes[0])
                queries.append(held.get(pair[0],zero))
            entry = dict(count=0)
            if np.sum(queries)>0:
                entry = study_group(sources,references,fit_counts,queries,audit)
            entry["full"] = full
            local[style] = entry
            outcomes[style][group] = entry
        checkpoint(group,local)
    return outcomes


def evaluate(rows, seed):
    available = [r for r in rows.values() if r["count"]]
    if len(available)<2:
        return dict(status="INSUFFICIENT_SUPPORT",groups=len(available))
    own, perm, learned_perm, learned, lo, hi = np.asarray([r["scores"] for r in available]).T
    vals = np.column_stack((own-perm,own-learned,own-hi,own-lo,learned-learned_perm))
    n = len(vals)
    mean = vals.mean(axis=0)
    omissions = np.vstack((mean,(vals.sum(axis=0)-vals)/(n-1)))
    low,high = omissions.min(axis=0),omissions.max(axis=0)
    draws = np.random.default_rng(seed).integers(n,size=(2000,n))
    ci = np.quantile(vals[draws].mean(axis=1),[.025,.975],axis=0)
    def short(i):
        return bool(low[i]>.0100001 and ci[0,i]>.0050001)
    def within(i):
        return bool(high[i]<.0049999 and ci[1,i]<.0099999)
    converted = within(1)
    any_fit = within(3)
    advantage = short(4)
    if n<8 or sum(r["count"] for r in available)<600:
        status = "INSUFFICIENT_SUPPORT"
    elif short(2):
        status = "EVERY_STATIONARY_CHANNEL_SHORT"
    elif short(0) and converted and advantage:
        status = "FITTED_CHANNEL_RESOLVES_KEY_DEFICIT"
    elif converted:
        status = "FITTED_CHANNEL_WITHIN_MARGIN"
    elif short(0) and any_fit:
        status = "ORACLE_CHANNEL_REMOVES_DEFICIT"
    else:
        status = "UNRESOLVED"
    return dict(status=status,groups=n,signs=sum(r["count"] for r in available),loss=mean.tolist(),
                omission_low=low.tolist(),omission_high=high.tolist(),interval=ci.tolist(),
                permutation_short=short(0),fit_within=converted,oracle_within=any_fit,
                advantage=advantage,max_held_gap=float(np.max(hi-lo)))
