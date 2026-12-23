"""Positive boundary-cell masses for the qualified word-frozen fresh hurdle law."""
from math import isfinite, log

import numpy as np

from src.statistics.stopped_word_stock import word_log_probability
from src.statistics.vocabulary_tilt import log_sum


def edge_exclusion_log_mass(rows, width, first, last, excluded):
    """Raw path mass with fixed edges, excluding finite words by first trie exit.

    No subtraction of nearly equal total and forbidden masses is used.
    Dense log contractions are a qualification implementation, not a cost claim.
    """
    assert 1 <= width <= 512
    index, p = rows.law.index, rows.p
    first_code, last_code = index[first], index[last]
    assert first_code < rows.glyphs and last_code < rows.glyphs
    forbidden = {w for w in excluded if len(w) == width and w[0] == first and w[-1] == last}
    if width == 1:
        if first != last or first in forbidden:
            return -np.inf
        return log(p[rows.a, rows.b, first_code])+log(p[rows.b, first_code, rows.space])
    logs = np.log(p)
    terminal = logs[:, :, last_code]+logs[:, last_code, rows.space][None, :]
    backward = [terminal]
    for _ in range(width-2):
        backward.append(np.logaddexp.reduce(
            logs[:, :, :rows.glyphs]+backward[-1][:, :rows.glyphs][None, :, :], axis=2))
    prefix = float(logs[rows.a, rows.b, first_code])
    total = prefix+float(backward[width-2][rows.b, first_code])
    if not forbidden:
        return total
    if width == 2:
        return -np.inf
    trie = {}
    for word in forbidden:
        node = trie
        for char in word[1:-1]:
            node = node.setdefault(index[char], {})
    terms, pending = [], [(1, rows.b, first_code, prefix, trie)]
    while pending:
        position, a, b, mass, node = pending.pop()
        if position == width-1:
            continue  # Every surviving trie path is one forbidden whole word.
        for c in range(rows.glyphs):
            value = mass+float(logs[a, b, c])
            if c in node:
                pending.append((position+1, b, c, value, node[c]))
            else:
                terms.append(value+float(backward[width-2-position][b, c]))
    return log_sum(terms)


def hurdle_cell_log_mass(law, word):
    """P(first,last,fitting-class,qualified-seen | supplied width, full history)."""
    fresh = law.kernel.fresh
    assert len(word) == fresh.width
    unknown = int(word not in law.kernel.stock)
    pool, _, _ = law.parts(unknown)
    seen = word in pool
    raw_word = word_log_probability(fresh.rows, word, fresh.normalizer)
    # The fresh hurdle differs from raw EOS-conditioned spelling by one constant
    # within a fitting-known/unfamiliar x seen/unseen cell.
    factor = law.log_probability(word)-raw_word
    if not unknown:
        selected = [i for i, w in enumerate(fresh.group['words'])
                    if w[0] == word[0] and w[-1] == word[-1] and (w in pool) == seen]
        raw = log_sum([fresh.known_logs[i]-fresh.normalizer for i in selected])
    elif seen:
        raw = log_sum([word_log_probability(fresh.rows, w, fresh.normalizer)
                       for w in pool if w[0] == word[0] and w[-1] == word[-1]])
    else:
        excluded = set(fresh.group['words'] if fresh.group else ()) | set(pool)
        raw = edge_exclusion_log_mass(fresh.rows, fresh.width, word[0], word[-1], excluded)-fresh.normalizer
    assert isfinite(raw+factor) and raw+factor <= 1e-8
    return raw+factor
