"""Complete retained-record laws with fixed boundaries and first-matched memory."""
from collections import Counter, defaultdict
from itertools import accumulate
from functools import lru_cache
from math import fsum, log, log2
import numpy as np

from tools.E2200_models import AdaptiveRows, spans
from src.statistics.boundary_preserving_edits import IntegratedRate

CONTINUE, SPACE, END = range(3)
LN2 = log(2)


class BoundaryLaw:
    """Fixed other-fold boundary probabilities in two declared word roles."""

    def __init__(self, texts, alphabet, audit=False):
        self.alphabet = tuple(alphabet)
        self.index = {char: j for j, char in enumerate(alphabet)}
        self.start = len(alphabet)
        self.audit = audit
        self.total = np.zeros((2, 3), dtype=np.int64)
        self.mono = defaultdict(lambda: np.zeros(3, dtype=np.int64))
        self.tri = defaultdict(lambda: np.zeros(3, dtype=np.int64))
        self.records = 0
        for text in texts:
            assert text and not text.startswith(" ") and not text.endswith(" ") and "  " not in text
            assert len(text.split(" ")) >= 2
            a = b = self.start
            word_index = 0
            for j, char in enumerate(text):
                c = self.index[char]
                a, b = b, c
                if char == " ":
                    word_index += 1
                    continue
                event = END if j + 1 == len(text) else SPACE if text[j + 1] == " " else CONTINUE
                role = int(word_index > 0)
                assert role or event != END
                self.total[role, event] += 1
                self.mono[role, b][event] += 1
                self.tri[role, a, b][event] += 1
            self.records += 1
        assert self.records and all(self.total.sum(axis=1))
        self.p = np.zeros((2, self.start + 1, self.start + 1, 3))
        for role in range(2):
            width = 2 if role == 0 else 3
            base = (self.total[role, :width] + 1) / (self.total[role, :width].sum() + width)
            for b in range(self.start + 1):
                one = self.mono.get((role, b), np.zeros(3, dtype=np.int64))[:width]
                middle = (20 * base + one) / (20 + one.sum())
                for a in range(self.start + 1):
                    two = self.tri.get((role, a, b), np.zeros(3, dtype=np.int64))[:width]
                    if audit:
                        values = [(20 * float(middle[k]) + int(two[k])) / (20 + int(sum(two))) for k in range(width)]
                    else:
                        values = (20 * middle + two) / (20 + two.sum())
                    self.p[role, a, b, :width] = values
        assert self.p[0, :, :, END].max() == 0
        assert self.p[0, :, :, SPACE].min() > 0 and self.p[1, :, :, END].min() > 0
        assert np.max(abs(self.p.sum(axis=3) - 1)) < 1e-12

    def row(self, first_word, a, b):
        return self.p[0 if first_word else 1, a, b]

    def export(self):
        return dict(
            alphabet=list(self.alphabet),
            records=self.records,
            total=self.total.tolist(),
            mono=[[role, b, value.tolist()] for (role, b), value in sorted(self.mono.items())],
            tri=[[role, a, b, value.tolist()] for (role, a, b), value in sorted(self.tri.items())],
            minimum_first_space=float(self.p[0, :, :, SPACE].min()),
            minimum_later_end=float(self.p[1, :, :, END].min()),
        )


class SourceStatistics:
    """Source-count transition vectors of the qualified three-state LOCAL law."""

    def __init__(self, pool, index, onset, persistence):
        self.size = len(index)
        self.onset = onset
        self.persistence = persistence
        self.n = len(pool)
        assert 0 <= onset < 1 and 0 <= persistence < 1
        self.single = np.zeros(self.size)
        following = np.zeros(self.size)
        pairs = np.zeros((self.size, self.size))
        following_pair = np.zeros((self.size, self.size))
        triples = defaultdict(lambda: np.zeros(self.size))
        codes = [index[char] for char, _ in pool]
        valid = [flag and j + 1 < len(pool) for j, (_, flag) in enumerate(pool)]
        for j, c in enumerate(codes):
            self.single[c] += 1
            if valid[j]:
                following[c] += 1
            if j and valid[j - 1]:
                a = codes[j - 1]
                pairs[a, c] += 1
                if valid[j]:
                    following_pair[a, c] += 1
            if j >= 2 and valid[j - 2] and valid[j - 1]:
                triples[codes[j - 2], codes[j - 1]][c] += 1
        self.one = np.divide(pairs, following[:, None], out=np.zeros_like(pairs), where=following[:, None] > 0)
        self.many = {
            key: value / following_pair[key] for key, value in triples.items() if following_pair[key] > 0
        }
        self.continue_pair = np.divide(
            following_pair, pairs, out=np.zeros_like(pairs), where=pairs > 0
        )
        self.start_one = onset * persistence * following / self.n if self.n else following

    def next(self, q, free, one, many, a, b):
        if not self.n:
            return q, np.zeros(self.size), np.zeros(self.size)
        fresh = free * (1 - self.onset) * q
        onset = free * self.onset * self.single / self.n
        old = np.zeros(self.size)
        if one:
            assert b < self.size
            old += one * self.one[b]
        if many:
            assert a < self.size and b < self.size and (a, b) in self.many
            old += many * self.many[a, b]
        next_one = free * self.start_one
        next_many = old * self.persistence * self.continue_pair[b] if b < self.size else np.zeros(self.size)
        raw = fresh + onset + old
        assert abs(float(raw.sum()) - 1) < 1e-11
        assert np.min(raw - next_one - next_many) > -1e-12
        return raw, next_one, next_many


class LetterFeatures:
    """Observable-prefix rows and LOCAL filter features, with a fixed source bank."""

    def __init__(self, law, params, local, audit=False):
        self.law = law
        self.params = params
        self.local = local
        self.audit = audit
        self.rows = AdaptiveRows(law, audit)
        self.pool = []
        self.space = law.index[" "]
        self.pending = None

    def begin_record(self):
        self.a = self.b = self.law.start
        self.free, self.one, self.many = 1.0, 0.0, 0.0
        self.characters = []
        self.statistics = SourceStatistics(
            self.pool, self.law.index, self.params["onset"], self.params["persistence"]
        ) if self.local else None
        self.pending = None

    def raw(self):
        if self.pending is None:
            q = self.rows.row(self.a, self.b)
            self.pending = self.statistics.next(
                q, self.free, self.one, self.many, self.a, self.b
            ) if self.local else (q, np.zeros(len(q)), np.zeros(len(q)))
        return self.pending[0]

    def letters(self):
        values = self.raw().copy()
        values[self.space] = 0
        normal = fsum(values) if self.audit else float(values.sum())
        assert normal > 0
        return values / normal

    def observe(self, char):
        c = self.law.index[char]
        raw = self.raw()
        assert raw[c] > 0
        if self.local:
            self.one = float(self.pending[1][c] / raw[c])
            self.many = float(self.pending[2][c] / raw[c])
            self.free = 1 - self.one - self.many
            assert self.free >= 1 - self.params["persistence"] - 1e-11
        self.rows.observe(self.a, self.b, c)
        self.a, self.b = self.b, c
        self.characters.append(char)
        self.pending = None

    def finish_record(self):
        text = "".join(self.characters)
        assert text and not text.startswith(" ") and not text.endswith(" ") and "  " not in text
        self.pool = spans.extend_pool(self.pool, text)
        return text


class WordMemory:
    """Occurrence-weighted earlier complete words, indexed by their first character."""

    def __init__(self):
        self.heads = defaultdict(list)
        self.counts = Counter()

    def observe(self, word):
        assert word and " " not in word
        self.heads[word[0]].append(word)
        self.counts[word] += 1

    def size(self, head):
        return len(self.heads.get(head, ()))

    def draw(self, head, rng):
        words = self.heads[head]
        return words[rng.randrange(len(words))]


class UnnormalizedRate:
    """Independent positive polynomial coefficients with factorial-Beta weights."""

    def __init__(self):
        self.logs = np.array([0.0])
        self.weights = np.array([0.0])
        self.n = 0

    def add(self, log_ratio):
        assert not np.isnan(log_ratio) and log_ratio != np.inf and self.n < 5000
        n = self.n + 1
        old = self.logs
        new = np.full(n + 1, -np.inf)
        new[0] = old[0]
        new[-1] = old[-1] + log_ratio
        if n > 1:
            new[1:-1] = np.logaddexp(old[1:], old[:-1] + log_ratio)
        weights = np.empty(n + 1)
        weights[:-1] = self.weights + np.log((n - np.arange(n)) / (n + 1))
        weights[-1] = -log(n + 1)
        self.logs, self.weights, self.n = new, weights, n

    def log_integral(self):
        values = self.logs + self.weights
        peak = float(max(values))
        return peak + log(fsum(np.exp(values - peak)))


def word_scores(word, separator, first_word, features, hazard, memory):
    """Pay a complete BASE/copy word kernel before updating its word memory."""
    assert word and " " not in word and separator in (SPACE, END)
    head = word[0]
    first = log2(features.letters()[features.law.index[head]])
    base = first
    features.observe(head)
    for char in word[1:]:
        h = hazard.row(first_word, features.a, features.b)
        base += log2(h[CONTINUE])
        base += log2(features.letters()[features.law.index[char]])
        features.observe(char)
    h = hazard.row(first_word, features.a, features.b)
    assert h[separator] > 0
    base += log2(h[separator])
    head_count = memory.size(head)
    if not head_count:
        copied = base
    elif not memory.counts[word]:
        copied = -np.inf
    else:
        copied = first + log2(memory.counts[word] / head_count)
        copied += log2(h[separator] / (h[SPACE] + h[END]))
    if separator == SPACE:
        features.observe(" ")
    memory.observe(word)
    return base, copied, first


def score_page(records, law, hazard, params, local, audit=False, budget=lambda: None):
    """Return BASE and integrated-cache densities in one declared traversal."""
    features = LetterFeatures(law, params, local, audit)
    memory = WordMemory()
    rate = UnnormalizedRate() if audit else IntegratedRate()
    previous_integral = 0.0
    base_total = cached_total = 0.0
    details = []
    for text in records:
        words = text.split(" ")
        assert len(words) >= 2
        features.begin_record()
        base_record = cached_record = 0.0
        for wi, word in enumerate(words):
            separator = END if wi + 1 == len(words) else SPACE
            base, copied, first = word_scores(word, separator, wi == 0, features, hazard, memory)
            rate.add((copied - base) * LN2)
            integral = rate.log_integral()
            cached = base + (integral - previous_integral) / LN2
            previous_integral = integral
            base_record += base
            cached_record += cached
            budget()
        assert features.finish_record() == text
        details.append([base_record, cached_record])
        base_total += base_record
        cached_total += cached_record
    assert abs(cached_total - base_total - previous_integral / LN2) < 1e-8
    return dict(
        full=[base_total, cached_total],
        records=details,
        rate_degree=rate.n,
        rate_log_integral=previous_integral,
        row_counts=features.rows.export(),
        word_counts=sorted(memory.counts.items()),
    )


def choose_letter(features, rng):
    probabilities = features.letters()
    c = rng.choices(range(features.law.start), cum_weights=tuple(accumulate(probabilities)), k=1)[0]
    char = features.law.alphabet[c]
    assert char != " "
    features.observe(char)
    return char


def generate_record(features, hazard, memory, weight, rng, max_characters=65536, max_words=16384):
    """Emit an unbounded-model record, with explicit computational censoring."""
    features.begin_record()
    word_index = 0
    while True:
        first_word = word_index == 0
        head = choose_letter(features, rng)
        if len(features.characters) > max_characters:
            raise RuntimeError("CENSORED_RECORD_CODEPOINT_CAP")
        copied = weight is not None and memory.size(head) and rng.random() < weight
        if copied:
            word = memory.draw(head, rng)
            for char in word[1:]:
                features.observe(char)
                if len(features.characters) > max_characters:
                    raise RuntimeError("CENSORED_RECORD_CODEPOINT_CAP")
            h = hazard.row(first_word, features.a, features.b)
            separator = rng.choices((SPACE, END), weights=(h[SPACE], h[END]), k=1)[0]
        else:
            letters = [head]
            separator = CONTINUE
            while separator == CONTINUE:
                h = hazard.row(first_word, features.a, features.b)
                separator = rng.choices((CONTINUE, SPACE, END), weights=h, k=1)[0]
                if separator == CONTINUE:
                    letters.append(choose_letter(features, rng))
                    if len(features.characters) > max_characters:
                        raise RuntimeError("CENSORED_RECORD_CODEPOINT_CAP")
            word = "".join(letters)
        memory.observe(word)
        word_index += 1
        if word_index > max_words:
            raise RuntimeError("CENSORED_RECORD_WORD_CAP")
        if separator == END:
            assert word_index >= 2
            return features.finish_record()
        features.observe(" ")
        if len(features.characters) > max_characters:
            raise RuntimeError("CENSORED_RECORD_CODEPOINT_CAP")


class ScaledBoundaryLaw:
    """A common fixed word-ending law with a supplied group-level END odds scale."""

    def __init__(self, boundary, scale):
        assert np.isfinite(scale) and scale > 0
        self.p = boundary.p.copy()
        total = self.p[:, :, :, SPACE] + self.p[:, :, :, END]
        denominator = self.p[:, :, :, SPACE] + scale * self.p[:, :, :, END]
        self.p[:, :, :, SPACE] = total * self.p[:, :, :, SPACE] / denominator
        self.p[:, :, :, END] = total * scale * boundary.p[:, :, :, END] / denominator
        assert np.max(abs(self.p.sum(axis=3) - 1)) < 1e-12

    def row(self, first_word, a, b):
        return self.p[0 if first_word else 1, a, b]


def boundary_evidence(texts, law, boundary):
    """Collect the common eligible SPACE/END odds, independently of content models."""
    log_odds = []
    endings = []
    for text in texts:
        a = b = law.start
        word_index = 0
        for j, char in enumerate(text):
            a, b = b, law.index[char]
            if char == " ":
                word_index += 1
                continue
            if j + 1 < len(text) and text[j + 1] != " ":
                continue
            if word_index == 0:
                assert j + 1 < len(text)
                continue
            h = boundary.row(False, a, b)
            assert h[SPACE] > 0 and h[END] > 0
            log_odds.append(log(h[END]) - log(h[SPACE]))
            endings.append(j + 1 == len(text))
    return np.asarray(log_odds), np.asarray(endings, dtype=bool)


def extent_log_probability(log_odds, endings, audit=False):
    """Integrate a Gamma(2,1) END-odds multiplier once per physical group."""
    assert len(log_odds) == len(endings) and np.all(np.isfinite(log_odds))
    if not len(log_odds):
        return 0.0
    count = int(sum(endings))
    constant = fsum(float(x) for x in log_odds[endings])

    def slope(u):
        x = u + log_odds
        logistic = np.exp(-np.logaddexp(0.0, -x))
        return count + 2 - np.exp(u) - float(logistic.sum())

    low, high = -100.0, log(count + 2) + 2
    assert slope(low) > 0 and slope(high) < 0
    for _ in range(80):
        middle = (low + high) / 2
        if slope(middle) > 0:
            low = middle
        else:
            high = middle
    mode = (low + high) / 2

    def log_density_u(u):
        return (count + 2) * u - np.exp(u) - fsum(np.logaddexp(0.0, u + log_odds)) + constant

    peak = log_density_u(mode)
    left, right = mode - 1, mode + 1
    while log_density_u(left) > peak - 60:
        left -= 1
    while log_density_u(right) > peak - 60:
        right += 1
    tail = np.exp(log_density_u(left) - peak) / slope(left)
    tail += np.exp(log_density_u(right) - peak) / -slope(right)
    assert tail < 1e-12
    previous = None
    for width in (128, 256, 512, 1024):
        nodes, weights = _legendre_rule(width)
        if audit:
            x = (nodes + 1) / 2
            u = mode + np.log(x) - np.log1p(-x)
            values = np.array([
                log_density_u(float(v)) - log(float(z)) - log1p_negative(float(z)) - peak
                for v, z in zip(u, x, strict=True)
            ])
            integral = fsum(float(w) * float(np.exp(v)) for w, v in zip(weights / 2, values, strict=True))
        else:
            u = (nodes + 1) * (right - left) / 2 + left
            values = np.array([log_density_u(float(v)) - peak for v in u])
            integral = float(np.dot(weights, np.exp(values))) * (right - left) / 2
        assert integral > 0
        if previous is not None and abs(integral - previous) / integral < 1e-11:
            return peak + log(integral)
        previous = integral
    raise RuntimeError("ENDING_INTEGRAL_DID_NOT_CONVERGE")


def log1p_negative(x):
    return float(np.log1p(-x))


@lru_cache(maxsize=4)
def _legendre_rule(width):
    return np.polynomial.legendre.leggauss(width)
