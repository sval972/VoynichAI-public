"""E1107 fixed, normalized conditional boundary models; no corpus I/O."""
from collections import Counter, defaultdict
from math import fsum, log2
import random

KINDS = ('CTX', 'EDGE', 'LEX', 'REMOTE', 'STATE')
CONTRASTS = {'state_over_lex': ('LEX', 'STATE'),
             'lex_over_edge': ('EDGE', 'LEX'),
             'remote_over_edge': ('EDGE', 'REMOTE')}

def triples(words):
    if any(not w for w in words):
        raise ValueError('Empty word cannot be bridged')
    for i in range(2, len(words)):
        a, b, target = words[i-2:i+1]
        role = 'THIRD' if i == 2 else ('LAST' if i == len(words)-1 else 'MIDDLE')
        yield dict(index=i, c=(min(3, len(b)), min(3, len(target)), role),
                   w=tuple(b), e=b[-1], x=a[-1], y=target[0])

def key(kind, row):
    c = tuple(row['c'])
    if kind == 'CTX':
        return (c,)
    if kind == 'EDGE':
        return c, row['e']
    if kind == 'LEX':
        return c, tuple(row['w'])
    if kind == 'REMOTE':
        return c, row['e'], row['x']
    if kind == 'STATE':
        return c, tuple(row['w']), row['x']
    raise ValueError(kind)

class ScreeningModel:
    def __init__(self, rows, alphabet):
        self.alphabet = tuple(alphabet)
        if not self.alphabet or len(set(alphabet)) != len(alphabet):
            raise ValueError('Invalid alphabet')
        self.pooled = Counter()
        self.tables = {k: defaultdict(Counter) for k in KINDS}
        self.cache = {}
        for row in rows:
            if row['y'] not in self.alphabet or row['e'] not in self.alphabet or row['x'] not in self.alphabet:
                raise ValueError('Unsupported unit')
            self.pooled[row['y']] += 1
            for kind in KINDS:
                self.tables[kind][key(kind, row)][row['y']] += 1
        if not self.pooled:
            raise ValueError('Empty fitting sample')
        denominator = sum(self.pooled.values()) + len(alphabet) / 2
        self.base = tuple((self.pooled[y] + .5) / denominator for y in self.alphabet)

    def probabilities(self, kind, row):
        context = key(kind, row)
        cachekey = kind, context
        if cachekey in self.cache:
            return self.cache[cachekey]
        parent = {'CTX': None, 'EDGE': 'CTX', 'LEX': 'EDGE',
                  'REMOTE': 'EDGE', 'STATE': 'LEX'}[kind]
        backoff = self.base if parent is None else self.probabilities(parent, row)
        counts = self.tables[kind].get(context, {})
        total = sum(counts.values())
        answer = tuple((counts.get(y, 0) + 20 * p) / (total + 20)
                       for y, p in zip(self.alphabet, backoff))
        if abs(fsum(answer) - 1) > 1e-12 or min(answer) <= 0:
            raise ArithmeticError('Invalid probability law')
        self.cache[cachekey] = answer
        return answer

    def support(self, kind, row):
        return sum(self.tables[kind].get(key(kind, row), {}).values())

    def snapshot(self):
        return dict(alphabet=self.alphabet, pooled=dict(self.pooled),
                    tables={k: [dict(key=ctx, counts=dict(counts))
                                for ctx, counts in sorted(t.items())]
                            for k, t in self.tables.items()})

def summarize(rows, seed=1107, replicates=2000):
    by_group = defaultdict(list)
    for row in rows:
        by_group[row['group']].append(row)
    groups = []
    for group, selected in sorted(by_group.items()):
        losses = {k: fsum(-log2(r['p'][k]) for r in selected) / len(selected) for k in KINDS}
        groups.append(dict(group=group, fold=selected[0]['fold'], n=len(selected), losses=losses,
                           gains={name: losses[a]-losses[b] for name, (a,b) in CONTRASTS.items()}))
    output = dict(n=len(rows), groups=groups,
                  token_losses={k: fsum(-log2(r['p'][k]) for r in rows)/len(rows) for k in KINDS},
                  group_losses={k: fsum(g['losses'][k] for g in groups)/len(groups) for k in KINDS},
                  gains={}, support={k: sum(r['support'][k] > 0 for r in rows) for k in KINDS})
    rng = random.Random(seed)
    draws = {name: [] for name in CONTRASTS}
    for _ in range(replicates):
        sample = [groups[rng.randrange(len(groups))] for _ in groups]
        for name in CONTRASTS:
            draws[name].append(fsum(g['gains'][name] for g in sample)/len(groups))
    for name, (a,b) in CONTRASTS.items():
        ordered = sorted(draws[name])
        def quantile(q):
            index = (len(ordered)-1)*q
            lo = int(index)
            return ordered[lo] + (index-lo)*(ordered[min(lo+1,len(ordered)-1)]-ordered[lo])
        gain = output['group_losses'][a]-output['group_losses'][b]
        output['gains'][name] = dict(equal_group=gain,
            token=output['token_losses'][a]-output['token_losses'][b],
            bootstrap_low=quantile(.025), bootstrap_high=quantile(.975),
            criterion=gain > .01 and quantile(.025) > 0)
    return output
