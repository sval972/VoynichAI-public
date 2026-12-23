"""Reallocate scaffold mass to causal recurrence classes without donor draws."""

from collections import defaultdict
from functools import lru_cache
from math import exp, fsum, log, log1p

from src.statistics import scaffold_reuse as baseline


LAWS = ('BASE','EXACT','RELATION')
GRID = (0.,.25,.5,1.,2.,4.)
TIE = 1e-10


def signatures(word,key):
    return [(key,i,word[:i]+word[i+1:]) for i in range(len(word))]


def augment(donors,vocabulary,alphabet,key,budget):
    candidates = set()
    ungrouped = 0
    for word in sorted(donors):
        budget()
        scaffold = key(word)
        if scaffold is None:
            continue
        for i,old in enumerate(word):
            for glyph in alphabet:
                if glyph==old:
                    continue
                candidate = word[:i]+glyph+word[i+1:]
                if candidate in vocabulary or candidate in candidates:
                    continue
                observed = key(candidate)
                ungrouped += observed is None
                if observed==scaffold:
                    candidates.add(candidate)
    return candidates,ungrouped


def index_words(vocabulary,key):
    index = defaultdict(list)
    for word in sorted(vocabulary):
        scaffold = key(word)
        if scaffold is not None:
            for signature in signatures(word,scaffold):
                index[signature].append(word)
    return index


def neighbors(index,word,key):
    return tuple(sorted({w for signature in signatures(word,key) for w in index.get(signature,()) if w!=word}))


class Template:
    def __init__(self,stock,augmentation,budget=lambda:None):
        self.stock = stock
        self.vocabulary = frozenset(stock.vocabulary|augmentation)
        self.index = index_words(self.vocabulary,stock.key)
        buckets = defaultdict(lambda:([],[]))
        for i,word in enumerate(sorted(self.vocabulary)):
            if i%512==0:
                budget()
            key = stock.key(word)
            if key is None:
                continue
            for values,p in zip(buckets[key],stock.probabilities(word),strict=True):
                values.append(p)
        self.masses = {key:tuple(map(fsum,parts)) for key,parts in buckets.items()}
        self.neighbors = lru_cache(maxsize=50_000)(self._neighbors)

    def _neighbors(self,word,key):
        return neighbors(self.index,word,key)


class History:
    def __init__(self,template):
        self.template = template
        self.stock = template.stock
        self.words = []
        self.exact = defaultdict(set)
        self.related = defaultdict(set)
        self.added = defaultdict(set)

    def observe(self,word):
        self.words.append(word)
        key = self.stock.key(word)
        if key is None or word in self.exact[key]:
            return
        self.exact[key].add(word)
        if word not in self.template.vocabulary:
            self.added[key].add(word)
        self.related[key].update((word,*self.template.neighbors(word,key)))

    def cells(self,key,audit):
        if audit:
            exact = {w for w in self.words if self.stock.key(w)==key}
            related = exact | {w for x in exact for w in self.template.neighbors(x,key)}
            return exact,related,exact-self.template.vocabulary
        return self.exact[key],self.related[key],self.added[key]


def probability_mass(stock,words):
    masses = [stock.probabilities(word) for word in sorted(words)]
    return tuple(fsum(row[z] for row in masses) for z in range(2))


def event(state,word,role,posterior,audit=False):
    base,weighted,updated = baseline.filter_word(state,word,role,posterior)
    key = state.stock.key(word)
    if key is None:
        return None,updated
    exact,related,added = state.cells(key,audit)
    if word not in state.template.vocabulary and word not in added:
        return None,updated
    static = state.template.masses.get(key,(0.,0.))
    extra = probability_mass(state.stock,added)
    total = tuple(a+b for a,b in zip(static,extra,strict=True))
    word_probabilities = state.stock.probabilities(word)
    mixture = tuple(a*b/base for a,b in zip(weighted,word_probabilities,strict=True))
    assert abs(fsum(mixture)-1)<1e-10
    terms = []
    for targets in (exact,related):
        fraction = tuple(a/b for a,b in zip(probability_mass(state.stock,targets),total,strict=True))
        assert all(0<=p<=1+1e-12 for p in fraction)
        terms.append((word in targets, fraction))
    return (mixture,*terms),updated


def gain(item,law,eta):
    if item is None or not eta or law=='BASE':
        return 0.
    mixture,exact,related = item
    member,ratios = exact if law=='EXACT' else related
    if not any(ratios):
        return 0.
    return log1p(eta*member)+log(fsum(p/(1+eta*r) for p,r in zip(mixture,ratios,strict=True)))


def fit_strength(events,law):
    values = [fsum(gain(x,law,eta) for x in events) for eta in GRID]
    maximum = max(values)
    return next(eta for eta,value in zip(GRID,values,strict=True) if maximum-value<=TIE),values


def sample(state,role,posterior,law,eta,rng,draw):
    z = baseline.choose_index(tuple(map(exp,posterior)),rng.random())
    previous_y = baseline.marks(state.words[-1])[1] if state.words else -1
    q = int(rng.random()<state.stock.q_rates[z][role,previous_y])
    word = draw(state.stock.components[z],q,rng)
    key = state.stock.key(word)
    if law!='BASE' and eta and key is not None and (word in state.template.vocabulary or word in state.added[key]):
        targets = state.exact[key] if law=='EXACT' else state.related[key]
        if targets:
            static = state.template.masses.get(key,(0.,0.))[z]
            extra = fsum(state.stock.probabilities(x)[z] for x in sorted(state.added[key]))
            choices = sorted(targets)
            probabilities = [state.stock.probabilities(x)[z] for x in choices]
            boosted = eta*fsum(probabilities)
            if rng.random()<boosted/(static+extra+boosted):
                word = choices[baseline.choose_index(probabilities,rng.random())]
    _,_,posterior = baseline.filter_word(state,word,role,posterior)
    state.observe(word)
    return word,posterior
