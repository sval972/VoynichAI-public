"""Proper train-only word distributions over opaque sign handles in [0, 65536)."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate, pairwise
from math import fsum, log2
from bisect import bisect_right
from random import Random


ALPHABET = 65536
END = -1


def splits(w):
    """Every ordered prefix, nonempty core and suffix, including empty flanks."""
    for i in range(len(w)):
        for j in range(i + 1, len(w) + 1):
            yield w[:i], w[i:j], w[j:]


class WordLaws:
    def __init__(self, words):
        self.lexicon = Counter(words)
        self.tokens = self.lexicon.total()
        if not self.tokens or any(not w or any(s < 0 or s >= ALPHABET for s in w)
                                  for w in self.lexicon):
            raise ValueError("Expected complete nonempty opaque words")
        self.letters = Counter()
        self.initial = Counter()
        self.transitions = defaultdict(Counter)
        self.slots = [Counter() for _ in range(3)]
        for w, n in self.lexicon.items():
            self.initial[w[0]] += n
            for c in w:
                self.letters[c] += n
            for a, b in pairwise(w + (END,)):
                self.transitions[a][b] += n
            # Initial cuts near thirds, preserving a nonempty core.
            i = len(w) // 3
            j = len(w) - i
            for slot, piece in zip(self.slots, (w[:i], w[i:j], w[j:])):
                slot[piece] += n
        self.signs = self.letters.total()
        self.stop = self.tokens / (self.signs + self.tokens)
        self.trans_mass = {c: t.total() for c, t in self.transitions.items()}
        # Three soft updates; fixed support from initial cuts, no lexical tie-breaking.
        alternatives = {w: [parts for parts in splits(w)
                            if all(p in s for p, s in zip(parts, self.slots))]
                        for w in self.lexicon}
        for _ in range(3):
            updated = [Counter() for _ in self.slots]
            for w, n in self.lexicon.items():
                routes = alternatives[w]
                weights = [self.slot_weight(parts) for parts in routes]
                norm = fsum(weights)
                for parts, weight in zip(routes, weights):
                    for stock, part in zip(updated, parts):
                        stock[part] += n * weight / norm
            self.slots = updated

    def slot_weight(self, parts):
        p, m, e = parts
        a, b, c = self.slots
        return a[p] * b[m] * c[e]

    def sign_probability(self, c):
        return (self.letters[c] + 1 / ALPHABET) / (self.signs + 1)

    def probabilities(self, w):
        if not w:
            raise ValueError("nonempty words only")
        shared = self.stop * (1-self.stop)**(len(w)-1)
        for c in w:
            shared *= self.sign_probability(c)
        shared = .5 * (shared + self.lexicon[w] / self.tokens)
        # The same full-word escape, including memorization, for both laws.
        slot = fsum(self.slot_weight(r) for r in splits(w)) / self.tokens**3
        char = (self.initial[w[0]] + self.sign_probability(w[0])) / (self.tokens + 1)
        for a, b in pairwise(w + (END,)):
            backoff = self.stop if b == END else (1-self.stop)*self.sign_probability(b)
            char *= (self.transitions.get(a, {}).get(b, 0) + backoff) / (self.trans_mass.get(a, 0) + 1)
        return .75*slot + .25*shared, .75*char + .25*shared


def one_edit(a, b):
    if abs(len(a)-len(b)) > 1 or a == b:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    short, long = (a, b) if len(a) < len(b) else (b, a)
    i = next((i for i, x in enumerate(short) if x != long[i]), len(short))
    return short[i:] == long[i+1:]


def fingerprint(model, runs):
    """Held per-word scores and observed adjacent event counts inside complete runs."""
    probability = lru_cache(maxsize=None)(model.probabilities)
    seen = set(model.lexicon)
    gains, novel_slot, novel_char = [], [], []
    slot_loss, char_loss = [], []
    repeats = edits = edges = 0
    for line in runs:
        for word in line:
            p, q = probability(word)
            a, b = -log2(p), -log2(q)
            slot_loss.append(a)
            char_loss.append(b)
            gains.append(b-a)
            if word not in seen:
                novel_slot.append(a)
                novel_char.append(b)
                seen.add(word)
        for a, b in pairwise(line):
            edges += 1
            repeats += a == b
            edits += one_edit(a, b)
    novel = len(novel_slot)
    return dict(words=len(gains), novel=novel, edges=edges, repeats=repeats, edits=edits,
                slot_loss=fsum(slot_loss)/len(gains), char_loss=fsum(char_loss)/len(gains),
                gain=fsum(gains)/len(gains),
                novel_slot=fsum(novel_slot)/novel if novel else None,
                novel_char=fsum(novel_char)/novel if novel else None,
                novel_gain=(fsum(novel_char)-fsum(novel_slot))/novel if novel else None)


def draw_from(counter):
    values = tuple(counter)
    cumulative = tuple(accumulate(counter.values()))
    def draw(rng):
        return values[bisect_right(cumulative, rng.random()*cumulative[-1])]
    return draw


def model_edges(model, draws=32768, seed=34010):
    """Monte Carlo reference for independent word draws from each normalized law."""
    glyph = draw_from(model.letters)
    first = draw_from(model.initial)
    words = draw_from(model.lexicon)
    slots = [draw_from(c) for c in model.slots]
    next_sign = {a:draw_from(c) for a,c in model.transitions.items()}

    def sign(rng):
        return rng.randrange(ALPHABET) if rng.random() < 1/(model.signs+1) else glyph(rng)

    def word(rng, slot):
        if rng.random() < .25:
            if rng.random() < .5:
                return words(rng)
            out = [sign(rng)]
            while rng.random() >= model.stop:
                out.append(sign(rng))
            return tuple(out)
        if slot:
            return tuple(s for stock in slots for s in stock(rng))
        out = [sign(rng) if rng.random() < 1/(model.tokens+1) else first(rng)]
        while True:
            a = out[-1]
            if rng.random() < 1/(model.trans_mass.get(a, 0)+1):
                b = END if rng.random() < model.stop else sign(rng)
            else:
                b = next_sign[a](rng)
            if b == END:
                return tuple(out)
            out.append(b)

    result = {}
    for slot, label in ((True, "slot"), (False, "char")):
        rng = Random(seed)
        exact = edits = 0
        for _ in range(draws):
            a, b = word(rng, slot), word(rng, slot)
            exact += a == b
            edits += one_edit(a, b)
        result[label] = dict(repeats=exact, edits=edits, draws=draws)
    return result
