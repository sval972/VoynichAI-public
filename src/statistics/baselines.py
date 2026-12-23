"""Descriptive statistics and the frozen E002 line-position randomization pilot."""
from __future__ import annotations
from collections import Counter, defaultdict
import math
import random
import statistics
import zlib


def entropy(counts):
    total = sum(counts.values())
    return -sum((n / total) * math.log2(n / total) for n in counts.values()) if total else None


def fingerprint(rows):
    tokens = [t for row in rows for t in row['strict_tokens']]
    counts, chars, pairs, contexts = Counter(tokens), Counter(), Counter(), Counter()
    adjacent = equal = 0
    for row in rows:
        words = row['strict_tokens']
        adjacent += len(words) - 1
        equal += sum(a == b for a, b in zip(words, words[1:]))
        for word in words:
            chars.update(word)
            pairs.update(zip(word, word[1:]))
            contexts.update(word[:-1])
    transition_count = sum(pairs.values())
    conditional = -sum((n / transition_count) * math.log2(n / contexts[a]) for (a, b), n in pairs.items()) if transition_count else None
    text = '\n'.join(' '.join(r['strict_tokens']) for r in rows).encode('ascii')
    return {'lines': len(rows), 'pages': len({r['page'] for r in rows}),
            'folio_groups': len({r['folio_group'] for r in rows}), 'tokens': len(tokens), 'types': len(counts),
            'type_token_ratio': len(counts) / len(tokens) if tokens else None,
            'mean_token_eva_length': statistics.mean(map(len, tokens)) if tokens else None,
            'token_entropy_bits_plugin': entropy(counts), 'eva_codepoint_entropy_bits_plugin': entropy(chars),
            'within_token_conditional_eva_entropy_bits_plugin': conditional,
            'within_token_transitions': transition_count,
            'hapax_types': sum(n == 1 for n in counts.values()),
            'adjacent_equal_token_rate_within_line': equal / adjacent if adjacent else None,
            'zlib9_bytes_per_input_byte': len(zlib.compress(text, level=9)) / len(text) if text else None,
            'top_20_tokens': counts.most_common(20),
            'eva_length_histogram': dict(sorted(Counter(map(len, tokens)).items())),
            'note': 'Selected train lines only; EVA codepoints are not established glyphs. No cross-token transitions, BOS/EOS, or padding. Plug-in estimates are sample-biased.'}


def line_contrasts(lengths):
    middle = sum(lengths[1:-1]) / (len(lengths) - 2)
    return lengths[0] - middle, lengths[-1] - middle


def holm_two(pvalues):
    order = sorted(range(2), key=lambda i: pvalues[i])
    adjusted = [0.0, 0.0]
    adjusted[order[0]] = min(1.0, 2 * pvalues[order[0]])
    adjusted[order[1]] = max(adjusted[order[0]], pvalues[order[1]])
    return adjusted


def percentile(values, q):
    values = sorted(values)
    position = (len(values) - 1) * q
    low = math.floor(position)
    high = math.ceil(position)
    return values[low] + (values[high] - values[low]) * (position - low)


def effect_summary(rows):
    effects = [line_contrasts([len(t) for t in r['strict_tokens']]) for r in rows]
    if not effects:
        return {'lines': 0}
    return {'lines': len(rows), 'folio_groups': len({r['folio_group'] for r in rows}),
            'first_minus_interior': statistics.mean(e[0] for e in effects),
            'last_minus_interior': statistics.mean(e[1] for e in effects)}


def position_test(rows, permutations=9999, seed=20260919, bootstrap=2000):
    if not rows:
        raise ValueError('No eligible rows')
    lines = [[len(t) for t in row['strict_tokens']] for row in rows]
    if any(len(x) < 3 for x in lines):
        raise ValueError('Lines need >=3 tokens')
    observed = [sum(x) / len(lines) for x in zip(*(line_contrasts(x) for x in lines))]
    # Uniform ordered endpoint pair is exactly equivalent to shuffling the full
    # line for these statistics, as interior order does not affect the mean.
    prepared = [(values, len(values), sum(values), len(values) - 2) for values in lines]
    rng = random.Random(seed)
    extreme = [0, 0]
    null_values = [[], []]
    null_sum, null_sumsq = [0.0, 0.0], [0.0, 0.0]
    for _ in range(permutations):
        sums = [0.0, 0.0]
        for values, n, total, denominator in prepared:
            i = rng.randrange(n)
            j = rng.randrange(n - 1)
            if j >= i: j += 1
            first, last = values[i], values[j]
            middle = (total - first - last) / denominator
            sums[0] += first - middle
            sums[1] += last - middle
        for k in range(2):
            value = sums[k] / len(lines)
            null_values[k].append(value)
            null_sum[k] += value
            null_sumsq[k] += value * value
            # Roundoff guard ensures inclusive ties (especially exact constant lines).
            extreme[k] += abs(value) >= abs(observed[k]) - 1e-12
    p = [(n + 1) / (permutations + 1) for n in extreme]
    grouped = defaultdict(list)
    for row, values in zip(rows, lines):
        grouped[row['folio_group']].append(line_contrasts(values))
    cluster_summaries = [(len(e), sum(v[0] for v in e), sum(v[1] for v in e)) for e in grouped.values()]
    brng = random.Random(seed + 1)
    samples = [[], []]
    for _ in range(bootstrap):
        selected = [brng.choice(cluster_summaries) for __ in cluster_summaries]
        denominator = sum(x[0] for x in selected)
        for k in range(2): samples[k].append(sum(x[k + 1] for x in selected) / denominator)
    result = {'lines': len(lines), 'pages': len({r['page'] for r in rows}), 'folio_groups': len(grouped),
              'permutations': permutations, 'seed': seed, 'bootstrap_replicates': bootstrap,
              'bootstrap_seed': seed + 1, 'endpoints': {}}
    adjusted = holm_two(p)
    for k, name in enumerate(['first_minus_interior', 'last_minus_interior']):
        mean = null_sum[k] / permutations
        sd = math.sqrt(max(0, null_sumsq[k] / permutations - mean * mean))
        result['endpoints'][name] = {'effect_eva_codepoints': observed[k], 'p_two_sided': p[k],
            'p_holm_two_endpoints': adjusted[k], 'permutations_at_least_as_extreme': extreme[k],
            'null_mean': mean, 'null_sd': sd,
            'null_95_reference_interval': [percentile(null_values[k], .025), percentile(null_values[k], .975)],
            'folio_bootstrap_95_interval': [percentile(samples[k], .025), percentile(samples[k], .975)],
            'equal_folio_weight_effect': statistics.mean(x[k + 1] / x[0] for x in cluster_summaries)}
    strata = {}
    for variable in ['L', 'H', 'I']:
        strata[variable] = {}
        for value in sorted({r['effective_variables'].get(variable, 'unknown') for r in rows}):
            selected = [r for r in rows if r['effective_variables'].get(variable, 'unknown') == value]
            strata[variable][value] = effect_summary(selected)
    strata['paragraph_start'] = {str(value): effect_summary([r for r in rows if r['paragraph_start'] == value]) for value in [False, True]}
    strata['paragraph_end'] = {str(value): effect_summary([r for r in rows if r['paragraph_end'] == value]) for value in [False, True]}
    result['mean_first_length'] = statistics.mean(x[0] for x in lines)
    result['mean_last_length'] = statistics.mean(x[-1] for x in lines)
    result['mean_line_interior_length'] = statistics.mean(statistics.mean(x[1:-1]) for x in lines)
    result['exploratory_strata_no_pvalues'] = strata
    return result
