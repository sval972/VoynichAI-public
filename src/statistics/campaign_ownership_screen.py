"""Apply the post-review E2360 screen to independently returned pair ratings."""
from fractions import Fraction
from itertools import product


def contrast(cells, chosen=0):
    return Fraction(4 * cells[chosen] - sum(cells), 3)


def score(blocks, ratings):
    """Two companion leaves, each with two (form, hub pair, companion pair) tuples.

    Each site pair is ordered target, control. Ratings use (hub case, companion
    case) keys. A recorded None is an abstention or unavailable comparison.
    Absent keys are incomplete work and may not trigger a scientific branch.
    """
    if len(blocks) != 2 or any(len(forms) != 2 for forms in blocks.values()):
        raise ValueError("Expected two forms on each of two companion leaves")
    sites, words, required = [], [], set()
    for forms in blocks.values():
        for word, a, b in forms:
            if len(a) != 2 or len(b) != 2:
                raise ValueError("A target and a matched control are required")
            sites.extend((*a, *b))
            words.append(word)
        required.update((a, b) for _, aa, _ in forms for a in aa for _, _, bb in forms for b in bb)
    if len(set(sites)) != 16 or len(set(words)) != 4:
        raise ValueError("Duplicate case or form")
    if set(ratings) != required:
        raise ValueError("Missing or unexpected rating records")
    if any(v is not None and (type(v) is not int or v not in (0, 1, 2)) for v in ratings.values()):
        raise ValueError("Invalid visual rating")
    details, contrasts, exchanges, candidates, complete = {}, {}, {}, [], []
    for leaf, forms in blocks.items():
        subtotal = Fraction()
        diagonal, crossed = [], []
        for i, (word, hub, companion) in enumerate(forms):
            _, other_hub, other_companion = forms[1-i]
            cells = [ratings[a,b] for a,b in product(hub, companion)]
            wrong = [ratings[hub[0], other_companion[0]], ratings[other_hub[0], companion[0]]]
            diagonal.append(cells[0])
            crossed.append(wrong[0])
            value = None
            if None not in cells:
                value = contrast(cells)
                subtotal += value
                complete.append(cells)
                if None not in wrong and cells[0] == 2 and max(cells[1:] + wrong) < 2:
                    candidates.append(word)
            details[word] = dict(matched=cells, exchanged_targets=wrong,
                                 contrast=float(value) if value is not None else None)
        contrasts[leaf] = subtotal / 2
        exchanges[leaf] = None if None in diagonal + crossed else sum(diagonal) - sum(crossed)
    observed = sum(contrasts.values()) / 2
    null = [sum(contrast(c, k) for c,k in zip(complete, choice, strict=True)) / 4
            for choice in product(range(4), repeat=len(complete))]
    exceed = sum(v >= observed for v in null)
    assessable = [v for v in exchanges.values() if v is not None]
    passed = (len(complete) >= 3 and min(contrasts.values()) > 0 and
              20 * exceed <= len(null) and any(v > 0 for v in assessable) and
              all(v >= 0 for v in assessable) and bool(candidates))
    return dict(details=details, leaf_contrasts={k:float(v) for k,v in contrasts.items()},
                exchanges=exchanges, supported=len(complete), observed=float(observed),
                upper_tail_count=exceed, permutations=len(null), upper_tail=exceed/len(null),
                individual_candidates=candidates, advances=passed)
