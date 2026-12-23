"""Independent graph/edit calculations shared with checked E153 verifier; no orchestration."""
import numpy as np
import math,itertools
def distance(a, b):
    last = list(range(len(b) + 1))
    for i, v in enumerate(a, 1):
        cur = [i]
        for j, w in enumerate(b, 1):
            cur.append(min(last[j] + 1, cur[-1] + 1, last[j - 1] + (v != w)))
        last = cur
    return last[-1]

def greedy(a):
    return [int(k) for k, g in itertools.groupby(a.argmax(axis=1)) if k != 0]

def graph_probability(a, target):
    T, C = a.shape
    top = a.max(axis=1, keepdims=True)
    lp = a - top - np.log(np.exp(a - top).sum(axis=1, keepdims=True))
    states = [0]
    for k in target:
        states.extend([k, 0])
    S = len(states)
    pred = np.zeros((S, 3), dtype=int)
    allowed = np.zeros((S, 3), dtype=bool)
    for s in range(S):
        choices = [s]
        if s > 0:
            choices.append(s - 1)
        if s > 1 and states[s] != 0 and (states[s] != states[s - 2]):
            choices.append(s - 2)
        for j, q in enumerate(choices):
            pred[s, j] = q
            allowed[s, j] = True
    alpha = np.full(S, -np.inf)
    alpha[0] = lp[0, 0]
    if S > 1:
        alpha[1] = lp[0, states[1]]
    for t in range(1, T):
        gathered = alpha[pred]
        gathered[~allowed] = -np.inf
        alpha = lp[t, states] + np.logaddexp.reduce(gathered, axis=1)
    return float(alpha[-1] if S == 1 else np.logaddexp(alpha[-1], alpha[-2]))

def metric(outputs):
    n = sum((z['target_length'] for z in outputs))
    e = sum((z['edit_errors'] for z in outputs))
    return dict(lines=len(outputs), target_codepoints=n, decoded_codepoints=sum((z['decoded_length'] for z in outputs)), edit_errors=e, CER=e / n if n else None, exact_lines=sum((z['edit_errors'] == 0 for z in outputs)), nonempty_outputs=sum((z['decoded_length'] > 0 for z in outputs)), CTC_loss_per_target=sum((z['reference_CTC_loss'] for z in outputs)) / n if n else None)

def near(a, b):
    assert set(a) == set(b)
    for k, v in a.items():
        if isinstance(v, float):
            assert math.isclose(v, b[k], rel_tol=1e-09, abs_tol=1e-08), (k, v, b[k])
        else:
            assert v == b[k], (k, v, b[k])
