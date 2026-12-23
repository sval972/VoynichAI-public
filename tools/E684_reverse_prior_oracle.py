"""Independent backward suffix maximization; no producer LM or decoder imports."""
from fractions import Fraction
from functools import lru_cache
from tools.E678_independent_supplied import projected

class ReversePriorOracle:
    def __init__(self, model):
        self.order = model['order']
        self.alphabet = frozenset(model['alphabet'])
        self.table = {tuple(r['context']): (dict(r['outcomes']), r['total'])
                      for r in model['context_counts']}
        self.initial = ('<BOS>',) * self.order

    @lru_cache(None)
    def probability(self, context, symbol):
        symbol = symbol if symbol in self.alphabet else '<UNK>'
        counts, total = self.table.get(context, ({}, 0))
        return Fraction(10 * counts.get(symbol, 0) + 1,
                        10 * total + len(self.alphabet))

    @lru_cache(None)
    def emit(self, context, text):
        p = Fraction(1)
        for c in text:
            symbol = c if c in self.alphabet else '<UNK>'
            p *= self.probability(context, symbol)
            context = (context + (symbol,))[-self.order:] if self.order else ()
        return context, p

    def score(self, text):
        context, p = self.emit(self.initial, text)
        return p * self.probability(context, '<EOS>')

    def solve(self, lattice):
        if lattice['any_reachable_unknown']:
            return 'ABSTAIN_PARTIAL', None, ()
        # First enumerate reachable states only, without retaining best prefixes.
        reachable = [{(lattice['initial_state'], self.initial)}]
        transitions = []
        for layer in lattice['layers']:
            edges = {}
            following = set()
            for state in sorted(reachable[-1]):
                edges[state] = []
                for arc in reversed(layer['arcs']):
                    if arc['before'] != state[0]:
                        continue
                    assert arc['unknown_reason'] is None
                    out = projected(arc['output'])
                    context, p = self.emit(state[1], out)
                    dest = (arc['after'], context)
                    edges[state].append((dest, out, p))
                    following.add(dest)
            transitions.append(edges)
            reachable.append(following)
        suffixes = {s: (self.probability(s[1], '<EOS>'), ('',))
                    for s in reachable[-1]}
        for edges in reversed(transitions):
            previous = {}
            for state, arcs in edges.items():
                best = None
                words = set()
                for dest, text, p in arcs:
                    tail_score, tails = suffixes[dest]
                    value = p * tail_score
                    if best is None or value > best:
                        best, words = value, set()
                    if value == best:
                        words.update(text + tail for tail in tails)
                assert best is not None
                previous[state] = (best, tuple(sorted(words)[:2]))
            suffixes = previous
        best, words = suffixes[(lattice['initial_state'], self.initial)]
        return ('UNIQUE_PRIOR_TOP' if len(words) == 1 else 'AMBIGUOUS_PRIOR_TOP',
                best, words)

    def certificate(self, lattice, certificate, best):
        from tools.E684_independent_prior import fraction
        state = lattice['initial_state']
        context = self.initial
        p = Fraction(1)
        text = ''
        assert len(certificate['path']) == len(lattice['layers'])
        for layer, step in zip(lattice['layers'], certificate['path'], strict=True):
            arc = layer['arcs'][step['arc_index']]
            assert arc['before'] == state and arc['unknown_reason'] is None
            out = projected(arc['output'])
            assert step['position'] == layer['position']
            assert step['projected_output'] == out
            assert step['lm_context_before'] == list(context)
            context, factor = self.emit(context, out)
            assert step['lm_context_after'] == list(context)
            assert fraction(step['chunk_factor']) == factor
            p *= factor
            text += out
            state = arc['after']
        assert state in lattice['final_states']
        assert certificate['final_lm_context'] == list(context)
        end = self.probability(context, '<EOS>')
        assert fraction(certificate['eos_factor']) == end
        assert p * end == best == self.score(text)
        assert certificate['projected_string'] == text
