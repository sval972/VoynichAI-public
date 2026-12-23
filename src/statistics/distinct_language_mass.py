"""Exact prior mass over a finite source language, after epsilon determinization."""
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from src.statistics.answer_count_projection import project_string
from src.statistics.exact_char_prior import EOS, fraction_record

class StateLimit(Exception):
    pass

def distinct_language_mass(lattice, prior, max_states=100000):
    if max_states < 1:
        raise ValueError('Positive state limit required')
    if lattice['any_reachable_unknown']:
        return dict(status='ABSTAIN_PARTIAL', mass=None, distinct_strings=None,
                    product_states=0, deterministic_states=0)
    edges = defaultdict(lambda: defaultdict(set))
    vertices = {}
    def vertex(label):
        if label not in vertices:
            vertices[label] = len(vertices)
        return vertices[label]
    start = vertex(('B', 0, lattice['initial_state']))
    for pos, layer in enumerate(lattice['layers']):
        for ai, arc in enumerate(layer['arcs']):
            if arc['output'] is None:
                raise ValueError('Literal graph contains unknown')
            a = vertex(('B', pos, arc['before']))
            b = vertex(('B', pos+1, arc['after']))
            text = project_string(arc['output'], 'LETTER_LITERAL_FOLD_V1')
            if not text:
                edges[a][None].add(b)
            else:
                for ci, c in enumerate(text):
                    dest = b if ci == len(text)-1 else vertex(('I', pos, ai, ci))
                    edges[a][c].add(dest)
                    a = dest
    finals = {vertex(('B', len(lattice['layers']), s)) for s in lattice['final_states']}
    @lru_cache(None)
    def closure(seeds):
        found, pending = set(seeds), list(seeds)
        while pending:
            for dest in edges[pending.pop()].get(None, ()):
                if dest not in found:
                    found.add(dest); pending.append(dest)
        return frozenset(found)
    deterministic = set()
    transitions = {}
    seen = set()
    @lru_cache(None)
    def visit(subset, context):
        state = (subset, context)
        seen.add(state)
        if len(seen) > max_states:
            raise StateLimit()
        deterministic.add(subset)
        accept = bool(finals.intersection(subset))
        total = prior.probability(context, EOS) if accept else Fraction(0)
        count = int(accept)
        if subset not in transitions:
            grouped = defaultdict(set)
            for v in subset:
                for c, dests in edges[v].items():
                    if c is not None: grouped[c].update(dests)
            transitions[subset] = [(c, closure(frozenset(d))) for c,d in sorted(grouped.items())]
        for c, dest in transitions[subset]:
            ctx, factor = prior.chunk(context, c)
            tail_mass, tail_count = visit(dest, ctx)
            total += factor * tail_mass
            count += tail_count
        return total, count
    try:
        mass, count = visit(closure(frozenset([start])), prior.initial())
    except StateLimit:
        return dict(status='CENSORED_STATE_LIMIT', mass=None, distinct_strings=None,
                    product_states=len(seen), deterministic_states=len(deterministic),
                    state_limit=max_states)
    return dict(status='COMPLETE', mass=fraction_record(mass), distinct_strings=count,
                product_states=len(seen), deterministic_states=len(deterministic),
                nfa_vertices=len(vertices), counts_distinct_strings_not_source_paths=True)

def edit_distance(a, b):
    """Unit-cost Levenshtein distance; caller preserves its source projection."""
    previous = list(range(len(b)+1))
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(row[-1]+1, previous[j]+1, previous[j-1]+int(x != y)))
        previous = row
    return previous[-1]

def meets_threshold(top_score, mass, numerator, denominator):
    if mass <= 0 or not 0 <= numerator <= denominator or denominator <= 0:
        raise ValueError('Invalid mass or threshold')
    return top_score * denominator >= mass * numerator
