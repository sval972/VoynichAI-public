"""Contact sets of a single unrecorded node under one-edit adjacency."""

from collections import defaultdict
from itertools import product


UNSEEN = '<UNSEEN_UNIT>'


def edits(sequence,alphabet):
    """Exactly one edit, plus identity, with nonempty results."""
    yield sequence
    for i,value in enumerate(sequence):
        left,right = sequence[:i],sequence[i+1:]
        if left or right:
            yield left+right
        for unit in alphabet:
            if value!=unit:
                yield left+(unit,)+right
    for i in range(len(sequence)+1):
        left,right = sequence[:i],sequence[i:]
        for unit in alphabet:
            yield left+(unit,)+right


class ContactIndex:
    def __init__(self, observed, audit=False):
        self.observed = observed
        self.alphabet = tuple(sorted({u for sequence in observed for u in sequence}))
        assert self.alphabet and UNSEEN not in self.alphabet
        self.audit = audit
        self.deletions = defaultdict(set)
        self.substitutions = defaultdict(set)
        if not audit:
            for sequence,components in observed.items():
                for i in range(len(sequence)):
                    shortened = sequence[:i]+sequence[i+1:]
                    self.deletions[shortened].update(components)
                    self.substitutions[i,shortened].update(components)

    def neighbors(self, sequence):
        if self.audit:
            return set().union(*(self.observed.get(value,()) for value in edits(sequence,self.alphabet)))
        found = set(self.observed.get(sequence,())) | self.deletions.get(sequence,set())
        for i in range(len(sequence)):
            short = sequence[:i]+sequence[i+1:]
            found.update(self.observed.get(short,()))
            found.update(self.substitutions.get((i,short),()))
        return found

    def patterns(self, targets, grounded, literal=False, budget=lambda:None):
        """All relevant contact masks, plus an omitted representation."""
        bits = {c:1<<i for i,c in enumerate(targets)}
        alphabet = self.alphabet+(UNSEEN,)
        options = {(0,False):None}
        candidates = set()
        donor = None
        for sequence,components in sorted(self.observed.items()):
            if donor is None and not grounded.isdisjoint(components):
                donor = sequence+(UNSEEN,)
                candidates.add(donor)
            if not bits.keys().isdisjoint(components):
                budget()
                candidates.update(edits(sequence,alphabet))
        for sequence in sorted(candidates):
            budget()
            if literal and sequence in self.observed:
                continue
            linked = self.neighbors(sequence)
            hit = sum(bits.get(c,0) for c in linked)
            root = not grounded.isdisjoint(linked)
            if hit or root:
                options.setdefault((hit,root),sequence)
        return options


def residual(n,hit,rooted):
    covered = hit.bit_count()
    return n-covered+int(covered>0 and not rooted)


def optimize(targets, channels, audit=False):
    """Combine three independently selectable encodings of one bridge."""
    n = len(targets)
    if audit:
        optimal = min((residual(n,mask,rooted) for mask,rooted in _direct(channels)),default=n)
    states = {(0,False):[]}
    for channel in channels:
        new = {}
        for (mask,root),used in sorted(states.items()):
            for (more,grounded),choice in sorted(channel.items()):
                new.setdefault((mask | more,root or grounded),used+[choice])
        states = new
    hit,rooted = min(states,key=lambda row:(residual(n,*row),row))
    score = residual(n,hit,rooted)
    if audit:
        assert score==optimal
    return dict(original=n,remaining=score,rooted=rooted,hit=[c for i,c in enumerate(targets) if hit>>i&1],
                representations=states[hit,rooted],state_count=len(states))


def _direct(channels):
    for path in product(*channels):
        mask = 0
        for m,_ in path:
            mask |= m
        yield mask,any(r for _,r in path)
