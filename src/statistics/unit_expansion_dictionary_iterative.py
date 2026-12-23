"""Typed production adapter to the frozen E492 explicit-stack engine.

Its prior audit ancestry is disclosed; later finite oracle checks are independent
of this engine. Literal model and conservative limits remain unchanged.
"""
from tools.E492_independent_on_demand_replay import replay
def infer_iterative(encoded,vocabulary,max_expansion=16,max_nodes=500000,
                    max_word_checks=500000,max_solutions=128):
    if any(type(v) is not int or v<1 for v in [max_expansion,max_nodes,max_word_checks,max_solutions]):raise ValueError('Positive integer bounds required')
    if not encoded or any(not row or any(type(u) is not int or u<0 for u in row) for row in encoded):raise ValueError('Opaque integer unit words required')
    if any(type(w) is not str or not w for w in vocabulary):raise ValueError('Nonempty literal vocabulary required')
    return replay(encoded,vocabulary,max_expansion,max_nodes,max_word_checks,max_solutions)
