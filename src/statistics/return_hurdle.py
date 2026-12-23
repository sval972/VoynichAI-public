"""Separate recent-word return propensity from conditional spelling identity."""
from math import exp, fsum, isfinite, log

import numpy as np

from src.statistics import recall_score_decomposition as partition
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.factored_word_rows import compile_stock
from src.statistics.shared_vocabulary_reuse import conditional_fresh_draw
from src.statistics.vocabulary_tilt import fit_offset, log_sum

MAX_ATTEMPTS = 128


def class_partition(kernel, unknown, audit=False):
    """Partition each unchanged channel within its fitting-vocabulary class."""
    if unknown:
        return partition.partition(kernel, audit)
    pool = frozenset(kernel.exact[0])
    if not pool:
        return pool, np.full(3, -np.inf), np.zeros(3)
    fresh = kernel.fresh
    stock = fresh.group["words"]
    if len(pool) == len(stock):
        return pool, np.zeros(3), np.full(3, -np.inf)
    _, normalizer = fresh.adjusted(0.)
    class_log = fresh.log_known - normalizer
    vectors = [kernel.component_logs(word, 0.) for word in sorted(pool)]
    inside = np.array([log_sum([row[column] for row in vectors]) - class_log
                       for column in range(3)])
    outside = np.zeros(3)
    for channel in (0, 1):
        if channel == 1 and not kernel.edit_totals[0]:
            inside[1], outside[1] = inside[0], outside[0]
            continue
        if inside[channel] >= -1e-8:
            # The fitting stock is finite. Sum its missing words positively.
            other = [kernel.component_logs(word, 0.)[channel]
                     for word in stock if word not in pool]
            outside[channel] = log_sum(other) - class_log
            inside[channel] = partition.log_complement(outside[channel])
        else:
            outside[channel] = partition.log_complement(inside[channel])
    inside[2], outside[2] = 0., -np.inf
    assert np.max(abs(np.logaddexp(inside, outside))) < 1e-9
    return pool, inside, outside


def event_logs(inside, outside, offset):
    """Preserve forced events and tilt the remaining binary return odds."""
    normalizer = float(np.logaddexp(outside, inside + offset))
    return inside + offset - normalizer, outside - normalizer


def fit_event_offsets(events):
    """Fit fixed-slope event offsets with the preselected two pseudo-events."""
    fitted = {}
    for unknown in (0, 1):
        selected = [row for row in events if row["unknown"] == unknown]
        cases = [(row["outside"], row["inside"], row["seen"], row["weight"])
                 for row in selected]
        cases.extend([(-log(2), -log(2), False, 1.),
                      (-log(2), -log(2), True, 1.)])
        result = fit_offset(cases)
        result.update(actual_events=len(selected),
                      actual_informative=sum(isfinite(row["inside"]) and
                                             isfinite(row["outside"]) for row in selected),
                      actual_returns=sum(row["seen"] for row in selected),
                      actual_weight=fsum(row["weight"] for row in selected),
                      pseudo_events=2, pseudo_weight=2.)
        fitted[str(unknown)] = result
    return fitted


class HurdleKernel:
    """One pre-target word snapshot with shared calibrated event probabilities."""

    def __init__(self, kernel, vocabulary_offset, return_offsets, substitution_weights,
                 audit=False):
        self.kernel = kernel
        self.vocabulary_offset = vocabulary_offset
        self.return_offsets = tuple(return_offsets)
        self.weights = tuple(substitution_weights)
        self.audit = audit
        self.partitions = {}
        assert len(self.return_offsets) == 2
        assert all(isfinite(value) for value in self.return_offsets)
        assert len(self.weights) == 3 and min(self.weights) > 0
        assert abs(fsum(self.weights) - 1) < 1e-12

    def parts(self, unknown):
        if unknown not in self.partitions:
            self.partitions[unknown] = class_partition(self.kernel, unknown, self.audit)[:3]
        return self.partitions[unknown]

    def log_probability(self, word, edited_identity=False):
        unknown = int(word not in self.kernel.stock)
        pool, inside, outside = self.parts(unknown)
        seen = word in pool
        adjusted = event_logs(inside[0], outside[0], self.return_offsets[unknown])
        selected = inside if seen else outside
        if edited_identity:
            original = self.kernel.log_probability(word, self.vocabulary_offset, self.weights)
            event = partition.mixture_mass(selected, self.weights)
        else:
            original = self.kernel.fresh.log_probability(
                word, self.kernel.stock, self.vocabulary_offset)
            event = selected[0]
        value = original + adjusted[0 if seen else 1] - event
        assert isfinite(value)
        return value

    def fresh_draw(self, unknown, seen, pool, rng):
        fresh = self.kernel.fresh
        if seen or not unknown:
            candidates = sorted(pool) if seen else [
                word for word in fresh.group["words"] if word not in pool]
            logs = [fresh.log_probability(word, self.kernel.stock, 0.) for word in candidates]
            maximum = max(logs)
            return rng.choices(candidates, weights=[exp(value - maximum) for value in logs], k=1)[0]
        for _ in range(MAX_ATTEMPTS):
            word, _, _ = conditional_fresh_draw(fresh, True, self.kernel.stock, rng)
            if word not in pool:
                return word
        stock = set(fresh.group["words"] if fresh.group else ()) | set(pool)
        combined = FactoredVocabularyKernel(
            fresh.rows, compile_stock(stock, fresh.rows.law.alphabet), fresh.width, self.audit)
        assert isfinite(combined.log_unknown)
        return combined.exclusion_draw(rng)

    def edited_draw(self, unknown, seen, pool, rng):
        kernel = self.kernel
        if not kernel.edit_totals[unknown]:
            return self.fresh_draw(unknown, seen, pool, rng)
        choices = kernel.position_weights[unknown].ravel()
        for _ in range(MAX_ATTEMPTS):
            chosen = rng.choices(range(len(choices)), weights=choices, k=1)[0]
            parent_index, position = divmod(chosen, kernel.fresh.width)
            mask = ~kernel.known[parent_index, position] if unknown else kernel.known[parent_index, position]
            weights = kernel.replacements[parent_index, position] * mask
            code = rng.choices(range(len(weights)), weights=weights, k=1)[0]
            donor = kernel.parents[parent_index]
            word = donor[:position] + kernel.index.letters[code] + donor[position+1:]
            if (word in pool) == seen:
                return word
        # Keep every eligible parent-position-character edge, including duplicates.
        candidates, weights = [], []
        for parent_index, donor in enumerate(kernel.parents):
            for position, original in enumerate(donor):
                for code, char in enumerate(kernel.index.letters):
                    in_stock = kernel.known[parent_index, position, code]
                    if char == original or in_stock == bool(unknown):
                        continue
                    word = donor[:position] + char + donor[position+1:]
                    if (word in pool) == seen:
                        candidates.append(word)
                        weights.append(kernel.counts[parent_index] *
                                       kernel.replacements[parent_index, position, code])
        assert candidates and fsum(weights) > 0
        return rng.choices(candidates, weights=weights, k=1)[0]

    def draw(self, rng, edited_identity=False):
        unfamiliar_probability, _ = self.kernel.fresh.adjusted(self.vocabulary_offset)
        unknown = int(rng.random() < unfamiliar_probability)
        pool, inside, outside = self.parts(unknown)
        adjusted = event_logs(inside[0], outside[0], self.return_offsets[unknown])
        seen = rng.random() < exp(adjusted[0])
        if not edited_identity:
            word = self.fresh_draw(unknown, seen, pool, rng)
        else:
            selected = inside if seen else outside
            logs = [log(weight) + mass for weight, mass in zip(self.weights, selected, strict=True)]
            maximum = max(logs)
            channel = rng.choices(range(3), weights=[exp(value - maximum) for value in logs], k=1)[0]
            bank = self.kernel.exact[unknown]
            if channel == 0:
                word = self.fresh_draw(unknown, seen, pool, rng)
            elif channel == 1:
                word = self.edited_draw(unknown, seen, pool, rng)
            elif bank:
                assert seen
                candidates = sorted(bank)
                word = rng.choices(candidates, weights=[bank[word] for word in candidates], k=1)[0]
            else:
                word = self.fresh_draw(unknown, seen, pool, rng)
        assert int(word not in self.kernel.stock) == unknown
        assert (word in pool) == seen and len(word) == self.kernel.fresh.width
        return word
