"""Common line-based fit statistics and the prespecified edge contrasts on known texts."""
from collections import Counter, defaultdict
from itertools import combinations
from math import fsum, log2
from statistics import mean

from src.statistics.physical_word_pairs import one_edit


def pmf(counts):
    n = sum(counts.values())
    return {k:v/n for k,v in sorted(counts.items())}


def entropy(counts):
    return -fsum(p*log2(p) for p in pmf(counts).values() if p)


def conditional_entropy(pairs):
    contexts = defaultdict(Counter)
    for (a,b),n in pairs.items():
        contexts[a][b] += n
    total = sum(pairs.values())
    return fsum(sum(v.values())*entropy(v) for v in contexts.values())/total if total else None


def summarize(lines):
    """Input is ordered (physical page id, complete nonempty word sequence)."""
    chars, pairs, lengths, words = Counter(), Counter(), Counter(), Counter()
    first, last, widths = Counter(), Counter(), Counter()
    pages, previous, indices = defaultdict(Counter), defaultdict(dict), Counter()
    positions, distances = defaultdict(Counter), Counter()
    exact = relatives = pair_support = tandem = tandem_opportunities = 0
    tandem_expected = 0.
    edge_start, edge_end = [], []
    for page, line in lines:
        if not line or any(not w for w in line):
            raise ValueError("Empty line or word")
        widths[len(line)] += 1
        if len(line) >= 3:
            interior = mean(map(len,line[1:-1]))
            edge_start.append(len(line[0])-interior)
            edge_end.append(len(line[-1])-interior)
        for a,b in combinations(line,2):
            pair_support += 1
            exact += a==b
            relatives += one_edit(a,b)
        for w in line:
            chars.update(w)
            pairs.update(zip(w,w[1:]))
            lengths[len(w)] += 1
            words[w] += 1
            first[w[0]] += 1
            last[w[-1]] += 1
            pages[page][w] += 1
            i = indices[page]
            if w in previous[page]:
                distances[i-previous[page][w]] += 1
            previous[page][w] = i
            indices[page] += 1
            for j,c in enumerate(w):
                positions[min(j+1,6)][c] += 1
            tandem += sum(a==b for a,b in zip(w,w[1:]))
            tandem_opportunities += len(w)-1
            tandem_expected += sum(n*(n-1) for n in Counter(w).values())/len(w)
    if not words:
        raise ValueError("No words")
    spectrum = Counter(words.values())
    result = {
        1:entropy(chars), 2:conditional_entropy(pairs), 3:pmf(lengths), 4:pmf(spectrum),
        5:spectrum[1]/len(words), 6:mean(sum(p*p for p in pmf(c).values()) for c in pages.values()),
        7:exact/pair_support if pair_support else None, 8:relatives/pair_support if pair_support else None,
        9:pmf(distances) if distances else None, 10:pmf(first), 11:pmf(last), 12:pmf(widths),
        13:{j:entropy(c) for j,c in positions.items()},
        15:(tandem-tandem_expected)/tandem_opportunities if tandem_opportunities else None,
        26:mean(edge_start) if edge_start else None, 27:mean(edge_end) if edge_end else None
    }
    return dict(statistics=result,support=dict(words=words.total(),types=len(words),pages=len(pages),
                within_line_pairs=pair_support,prior_identical=distances.total(),edge_lines=len(edge_start),
                within_word_pairs=pairs.total(),position_counts={j:c.total() for j,c in positions.items()}))
