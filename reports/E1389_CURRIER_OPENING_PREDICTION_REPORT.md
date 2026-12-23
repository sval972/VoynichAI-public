# E1389 — Shared interactions help predict Currier B opening glyphs

Cycle 63 block 4. `UNRESOLVED` for the registered comparison between OWN and
SHARED. Independent audit passed.

## Plain-language account

The earlier test gave the model two possible glyph pairings. Here it had to
predict the next word's opening glyph from the entire alphabet. Every model
used the same Currier B glyph frequencies. The models differed in what they
learned about which ending goes with which opening. One learned from B, one
from A, and one pooled A and B at equal weight.

All three interaction models predicted better than a frequency-only baseline
in both transcriptions. The pooled model had the best average score, though
its advantage over B alone did not pass the joint test. Pooling drew on two
sets of observations, each the size of the B-only set. A next test can compare
that pool with an equally sized pool drawn only from B. This would separate
the benefit of including A examples from the benefit of adding observations.

## Frozen evidence

The study scored 3,539 ZL B boundaries across 15 groups and 9,419 IT B
boundaries across 16 groups. All five group folds and 32 original donor draws
were retained. Each fit used the same smoothed B ending and opening marginals
from groups outside the query fold. No target glyph or candidate pair was
supplied. The table shows equal-group bits per boundary and resampling ranges.

| Contrast | ZL [range] | IT [range] |
| --- | ---: | ---: |
| OWN minus SHARED | -.037181 [-.066355, -.010753] | -.017871 [-.038412, .000066] |
| OWN minus MARGINAL | +.104628 [.039613, .170251] | +.165823 [.114066, .215745] |
| SHARED minus MARGINAL | +.141809 [.096905, .187766] | +.183694 [.148240, .218458] |
| OTHER minus MARGINAL | +.060424 [.028212, .095714] | +.113891 [.087618, .138488] |
| OWN minus SHARED, q flag component | -.003166 [-.012099, .006040] | -.000493 [-.006420, .005454] |
| OWN minus SHARED, glyph conditional on q flag | -.034015 [-.061132, -.012163] | -.017377 [-.035017, -.003001] |

The joint decision stays unresolved because the IT range for OWN minus SHARED
slightly crosses zero and neither range fits wholly inside the sufficiency
margin. The diagnostic favors SHARED primarily within the q/non-q categories.
This gives a proper conditional prediction on reused TRAIN views. It leaves
complete word production, language, and historical causation open and falls
short of an intermediate breakthrough.

## Verification and closure

The producer scaled the complete table. The auditor independently fit column
weights while normalizing rows. Both verified the common margins, preserved
cross-product odds, normalization and the diagnostic decomposition. All donor
sample digests reproduced the previous record. Four phase-specific numeric
archive passes closed under `93aa3f0883`.
