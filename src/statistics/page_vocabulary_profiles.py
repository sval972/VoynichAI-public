"""Normalized fitting-page vocabulary experts with explicit state reset boundaries."""
from collections import Counter, defaultdict
from math import exp, fsum, log, log1p

import numpy as np

from src.statistics.shared_vocabulary_reuse import conditional_fresh_draw
from src.statistics.vocabulary_tilt import log_sum

MODES = ("WORD_RESET", "RECORD", "PAGE")


class ProfileIndex:
    """Keep fitting-page complete-form counts and a physical-group-balanced prior."""

    def __init__(self, records):
        pages = defaultdict(Counter)
        groups = {}
        for row in records:
            page = row["page"]
            pages[page].update(row["text"].split(" "))
            assert page not in groups or groups[page] == row["group"]
            groups[page] = row["group"]
        assert pages
        self.pages = tuple(sorted(pages))
        self.counts = {page:dict(pages[page]) for page in self.pages}
        self.groups = groups
        self.global_counts = sum(pages.values(), Counter())
        self.stock = frozenset(self.global_counts)
        self.global_widths = self._width_groups(self.global_counts)
        self.widths = {page:self._width_groups(pages[page]) for page in self.pages}
        group_pages = Counter(groups.values())
        self.prior = np.array([1/(len(group_pages)*group_pages[groups[page]]) for page in self.pages])
        assert abs(float(self.prior.sum())-1) < 1e-12
        self.log_prior = np.log(self.prior)
        self.cache = {}

    @staticmethod
    def _width_groups(counts):
        widths = defaultdict(dict)
        for word in sorted(counts):
            widths[len(word)][word] = counts[word]
        return {width:dict(words=list(words), weights=list(words.values()), total=sum(words.values()))
                for width,words in widths.items()}

    def empirical(self, word, audit=False):
        """Every expert backs off to the same global count law for a missing width."""
        assert word in self.stock
        if not audit and word in self.cache:
            return self.cache[word]
        width = len(word)
        global_group = self.global_widths[width]
        values = []
        for page in self.pages:
            local = self.widths[page].get(width)
            count = self.counts[page].get(word,0) if local else self.global_counts[word]
            total = local["total"] if local else global_group["total"]
            values.append(count/total)
        vector = np.array(values)
        if not audit:
            vector.flags.writeable = False
            self.cache[word] = vector
        return vector

    def draw_empirical(self, width, posterior, rng):
        expert = rng.choices(range(len(self.pages)), weights=posterior, k=1)[0]
        page = self.pages[expert]
        local = self.widths[page].get(width)
        group = local if local else self.global_widths[width]
        word = rng.choices(group["words"], weights=group["weights"], k=1)[0]
        return word, local is None

    def export(self):
        return dict(pages=list(self.pages), counts=self.counts, groups=self.groups,
                    prior=self.prior.tolist(), global_counts=dict(self.global_counts),
                    positive_count_cells=sum(len(x) for x in self.counts.values()),
                    experts=len(self.pages), physical_groups=len(set(self.groups.values())),
                    missing_width_backoff="FITTING_GLOBAL_SAME_WIDTH")


class ProfileFilter:
    """Integrate every expert rather than selecting a favorable observed page."""

    def __init__(self, index, alpha, mode, audit=False):
        assert mode in MODES and 0 < alpha < 1
        self.index, self.alpha, self.mode, self.audit = index, alpha, mode, audit
        self.reset()

    def reset(self):
        self.log_posterior = self.index.log_prior.copy()

    def begin_record(self):
        if self.mode == "RECORD":
            self.reset()

    def prepare_word(self):
        if self.mode == "WORD_RESET":
            self.reset()

    def emissions(self, word, fresh_conditional):
        empirical = self.index.empirical(word, self.audit)
        log_empirical = np.full(len(empirical), -np.inf)
        positive = empirical > 0
        log_empirical[positive] = np.log(empirical[positive])
        return np.logaddexp(log1p(-self.alpha)+fresh_conditional, log(self.alpha)+log_empirical)

    def observe_known(self, word, fresh_conditional):
        self.prepare_word()
        emissions = self.emissions(word, fresh_conditional)
        if self.audit:
            terms = [float(p+e) for p,e in zip(self.log_posterior,emissions,strict=True)]
            maximum = max(terms)
            prediction = maximum+log(fsum(exp(x-maximum) for x in terms))
        else:
            prediction = log_sum(self.log_posterior+emissions)
        self.log_posterior += emissions-prediction
        assert abs(log_sum(self.log_posterior)) < 1e-9
        return prediction

    def log_probability(self, fresh, word, offset):
        base = fresh.log_probability(word,self.index.stock,offset)
        if word not in self.index.stock:
            # The unfamiliar component is exactly common and supplies no expert evidence.
            return base
        _,normalizer = fresh.adjusted(offset)
        known_mass = fresh.log_known-normalizer
        return known_mass+self.observe_known(word,base-known_mass)

    def draw(self, fresh, offset, rng):
        self.prepare_word()
        unknown_probability,_ = fresh.adjusted(offset)
        unknown = rng.random() < unknown_probability
        empirical_channel = not unknown and rng.random() < self.alpha
        if empirical_channel:
            word,fallback = self.index.draw_empirical(fresh.width,np.exp(self.log_posterior),rng)
            attempts,complement = 0,False
        else:
            word,attempts,complement = conditional_fresh_draw(fresh,unknown,self.index.stock,rng)
            fallback = False
        assert len(word) == fresh.width and (word not in self.index.stock) == unknown
        if not unknown:
            base = fresh.log_probability(word,self.index.stock,offset)
            _,normalizer = fresh.adjusted(offset)
            self.observe_known(word,base-fresh.log_known+normalizer)
        return dict(word=word, empirical_channel=empirical_channel,
                    missing_width_backoff=fallback,base_attempts=attempts,
                    positive_complement=complement)
