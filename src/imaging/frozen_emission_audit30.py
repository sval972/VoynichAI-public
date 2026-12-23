"""Fixed 30-class emission diagnostics. Scores are not glyph or confidence truth."""
import numpy as np
from src.imaging.null_posterior_diagnosis import bounded
from src.imaging.ctc_numpy import greedy_decode
from src.imaging.singleton_ctc import singleton_log_ratios


def emission_audit(logits):
    a = bounded(logits)
    if a.shape[1] != 30:
        raise ValueError('The frozen E169 alphabet requires exactly 30 classes')
    path = a.argmax(axis=1)
    nonblank = int(np.count_nonzero(path))
    repeated = int(np.count_nonzero((path[1:] == path[:-1]) & (path[1:] != 0)))
    greedy = greedy_decode(a)
    if len(greedy) != nonblank - repeated:
        raise ValueError('Greedy collapse identity failed')
    margin = a[:, 0] - a[:, 1:].max(axis=1)
    top = a.max(axis=1, keepdims=True)
    logp = a - top - np.log(np.exp(a - top).sum(axis=1, keepdims=True))
    ratios = singleton_log_ratios(a)
    winner = int(ratios.argmax()) + 1
    return dict(
        T=len(a), C=30, argmax_path=path.tolist(), greedy_labels=greedy,
        nonblank_argmax_frames=nonblank, adjacent_equal_nonblank_pairs=repeated,
        collapsed_length=len(greedy), all_frames_argmax_blank=nonblank == 0,
        minimum_blank_minus_best_other=float(margin.min()),
        maximum_blank_minus_best_other=float(margin.max()),
        empty_log_probability=float(logp[:, 0].sum()),
        singleton_log_ratios=ratios.tolist(),
        maximum_singleton_log_ratio=float(ratios[winner - 1]),
        maximum_singleton_label=winner,
        positive_singleton_labels=[int(k + 1) for k in np.flatnonzero(ratios > 0)],
    )
