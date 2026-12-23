# E1914 - Inferred words from the preceding line weaken complete forecasts

## In plain language

We wanted to know whether the previous Voynich line helps
recover whole words in the next line. The model saw its
letters with all spaces removed, and estimated which complete
words it might contain. A second model used the same amount
of evidence for each word length and pair of end signs, but
redistributed it across known spellings of the same shape.
The actual preceding line's inferred words slightly reduced
the shortfall in repeated words. They lowered the score for
complete recorded divisions in both transcriptions. The
shape-matched comparison also missed the gain rule. Next
check whether reproducing short sequences of unspaced
letters is enough to retain the repetition pattern.

## Frozen evidence

**UNSPACED_LEXICAL_CONTEXT_OPEN**, freeze
`9c184887d0d1eaf07b7a55943fe3610c4bc255c8`. The exact
conservative link sets match E1108. There are 226 ZL links
in 35 physical groups and 1,213 IT links in 43 groups.
The mean redistributed mass is .62206 and .63071,
well above the .20 requirement. Every group and every
admitted link remains in the result.

| HISTORY minus reference, bits per recorded word | ZL | IT |
|---|---:|---:|
| BASE | -.00896 [-.01822, -.00144] | -.00314 [-.00614, -.00052] |
| SHAPE | -.00321 [-.00748, .00011] | -.00208 [-.00419, -.00019] |

All single-group deletion points are negative for both
comparisons. HISTORY reduces the repetition shortfall
from 1.091 to .977 per thousand word pairs in ZL and
1.427 to 1.222 in IT. Both remain outside the joint
equivalence screen. Counts meet equivalence under HISTORY
and SHAPE in both readings. Novelty remains open for
all three models. Keeping the actual cache identities has
no positive forecast result at the registered smoothing
scale. The controls address this fixed use of adjacent
context given the two streams. They leave other context
models, physical chronology and word identity open.
No intermediate breakthrough follows from this comparison.

## Verification and closure

AUDIT_PASS, maximum difference 1.36e-13. Verified both
conservative link inventories, all source journals and
output hashes. Producer 123.0 seconds, auditor 128.0,
below 122 MiB. Preserved the initial invented zero-link
fixture and both qualified full-size runs. The two exact
E008 TRAIN passes and four E1108 metadata passes are closed.
[Protocol](../experiments/E1914_UNSPACED_LEXICAL_CONTEXT_PROTOCOL.md) |
Closure
