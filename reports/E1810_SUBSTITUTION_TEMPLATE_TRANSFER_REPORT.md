# E1810 — Learned symbol affinities do not improve the held forecasts

## In plain language

We supplied a spelling pattern with one missing position
and asked which pair of symbols would fill it in two
related words. Each model saw the same known spellings.
The baseline used word frequencies. One rival learned a
preference for each symbol, and the other could also
prefer a particular pair. Neither learned from edits
on the spelling template it would be scored on.

The word-frequency baseline had the best average score
under both reference fits. Adding pair preferences reduced
the score relative to separate symbol preferences, with
group ranges that still include zero. Neither learned
model met the frozen rule. Next test whether related
spellings concentrate at the recorded join between the
two faces of the same leaf.

## Frozen evidence

**UNRESOLVED_SUBSTITUTION_TRANSFER**, **AUDIT_PASS**.
All fitting gates pass. Each reference scores 1,170 held
events on 68 templates in 28 physical groups. The agreed
source scope includes 441 line tails and 3,063 positions.
Held template halves and physical groups are excluded from
their affinity fits. The two laws use the same observed
events and separate off-fold word marginals.

| Contrast in bits per event | ZL mean and range | IT mean and range |
| --- | ---: | ---: |
| SIGN minus BASE | −.001221 [−.189762,+.162393] | −.070583 [−.263718,+.078767] |
| PAIR minus BASE | −.044563 [−.263038,+.143641] | −.133611 [−.343141,+.033332] |
| PAIR minus SIGN | −.043342 [−.151436,+.043402] | −.063028 [−.144343,+.004631] |

PAIR minus SIGN is negative after every single-group
deletion in both reference fits. All three models pass
the conditional i/e-touch calibration across both fits
and all deletions. None of the fitted models achieves
the predictive rule. The model is told that a
substitution occurred and receives the site and known
word support. This result leaves substitution incidence,
word production and historical mechanisms open.

The first enlarged invented fixture lacked required
duration examples and stopped during an invented fit.
The repaired fixture preserved those examples and exercised
all fits, up to 12,716 informative pairs per fold.
All original invented artifacts are retained. The scientific
protocol and native scope were unchanged.

Freeze `6f3139d3ec7a06c5ca99b2b70d1258da4122a02d`.
Both exact E008 derived TRAIN passes closed. Producer
8.31 s, auditor 10.00 s, under 134 MB, maximum audit
delta 6.25e−13. [Protocol](../experiments/E1810_SUBSTITUTION_TEMPLATE_TRANSFER_PROTOCOL.md)
and closure.
