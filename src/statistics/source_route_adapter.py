"""Lossless notation adapter; unit codes are not phonetic or physical claims."""
from itertools import product


def encode_routes(routes, direction):
    if direction not in ('FORWARD', 'REVERSED_UNITS'):
        raise ValueError('Explicit unit direction required')
    if not routes or any(not row or any(type(u) is not str or not u for u in row) for row in routes):
        raise ValueError('Nonempty string unit routes required')
    labels = sorted({u for row in routes for u in row})
    ids = {u: i for i, u in enumerate(labels)}
    ordered = [list(row) if direction == 'FORWARD' else list(reversed(row)) for row in routes]
    return dict(unit_labels=labels, code_routes=[list(row) for row in routes],
                oriented_code_routes=ordered, encoded=[[ids[u] for u in row] for row in ordered],
                direction=direction)


def route_matrix(source, queries):
    if not queries or len(set(queries)) != len(queries):
        raise ValueError('Unique frozen queries required')
    alternatives=[]
    for word in queries:
        matches=[g for g in source['graphs'] if g['word'] == word]
        if len(matches) != 1:
            raise ValueError('Unique source graph required')
        r=matches[0]['result']
        if r['status'] != 'COMPLETE' or not r['paths_complete'] or not r['code_sequences']:
            raise ValueError('Complete nonempty source routes required')
        seq=r['code_sequences']
        if len({tuple(row) for row in seq}) != len(seq):
            raise ValueError('Duplicate source routes are not silently removed')
        alternatives.append(seq)
    return [[list(row) for row in rows] for rows in product(*alternatives)]
