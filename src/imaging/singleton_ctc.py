"""Exact one-label CTC path sum relative to the empty transcript.

Every path collapsing to [k] has one nonempty contiguous run of label k,
with blank before and after. The result is a mathematical likelihood ratio,
not evidence that the image contains writing or a calibrated confidence.
"""
import numpy as np
from src.imaging.null_posterior_diagnosis import bounded


def singleton_log_ratios(logits):
    """Return log P([k])/P([]), for k=1..C-1, using O(T*C) work."""
    a = bounded(logits)
    end = np.full(a.shape[1] - 1, -np.inf)
    total = np.full_like(end, -np.inf)
    for row in a:
        end = (row[1:] - row[0]) + np.logaddexp(0.0, end)
        total = np.logaddexp(total, end)
    return total


def uniform_gap_bound(time_steps, minimum_gap):
    """Worst singleton log ratio when blank-minus-label >= minimum_gap.

    For a given label k, every interval's log ratio is at most its length
    times -minimum_gap. Equality holds for constant blank-minus-k gaps.
    Only nonnegative gaps are admitted for this argmax-blank bound.
    """
    if not isinstance(time_steps, (int, np.integer)) or not 1 <= time_steps <= 512:
        raise ValueError('T1..512 integer required')
    if not np.isscalar(minimum_gap) or not np.isfinite(minimum_gap) or not 0 <= minimum_gap <= 20000:
        raise ValueError('finite nonnegative gap required')
    end = -np.inf
    total = -np.inf
    for _ in range(time_steps):
        end = -float(minimum_gap) + np.logaddexp(0.0, end)
        total = np.logaddexp(total, end)
    return float(total)
