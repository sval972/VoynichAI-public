# E1862 - Local edit pairing improves the forecast but misses the joint target

## In plain language

Earlier tests found that joining familiar pieces helps predict unfamiliar
line endings, but that model produces too few neighbors with similar
spellings. This experiment adds a rule that favors a one-sign edit
between some neighboring words. The rule changes only how words are
paired. It leaves each word's own probability and the expected rate of
unfamiliar endings fixed.

In both transcriptions the added rule slightly improved line forecasts
and produced more one-edit neighbors. Both forecast gains were below the
required minimum, and both neighbor rates still fell short of the
required accuracy. The novel-ending frequency still passed. This leaves
open how much of the neighbor effect is local copying and how much comes
from another source. The separate width test asks whether the joining
model can predict endings without receiving their recorded widths.

## Frozen comparison

| EVA witness | Groups / words / familiar adjacent pairs | PAIRED FUSE minus IID FUSE | PAIRED FUSE minus PAIRED BASE |
|---|---:|---:|---:|
| ZL | 43 / 5000 / 2495 | +.00954 [.00237,.01740] | +.11550 [.04399,.21601] |
| IT | 45 / 12676 / 7303 | +.00719 [.00098,.01377] | +.08544 [.05077,.12629] |

Bits per original noninitial word, with equal physical group weighting.
All deletions preserve the positive paired-minus-independent direction
but fail the .015-bit threshold. Both paired-FUSE comparisons against
paired BASE pass. The retained marginal model accounts for most of the
complete score gain in this comparison.

| Witness | Metric | Observed | IID FUSE median | PAIRED FUSE median | Paired pass |
|---|---|---:|---:|---:|---|
| ZL | Novel final | .38458 | .36815 | .36815 | yes |
| IT | Novel final | .31138 | .28861 | .28861 | yes |
| ZL | Adjacent edit | .04470 | .02097 | .03217 | no |
| IT | Adjacent edit | .04531 | .02423 | .03991 | no |
| ZL | Cross-role exact | .00536 | .00274 | .00300 | yes |
| IT | Cross-role exact | .00695 | .00340 | .00346 | no |

Novelty is exactly matched across simulated IID and paired FUSE
cohorts. Adjacent edit observations fall inside the simulated extremes
for paired FUSE but exceed the frozen median-distance tolerance. The
ZL cross-role exact median still underproduces repeats but meets its
frozen tolerance. The model introduces no cross-line dependence. Roles
and widths were supplied. No native cut, meaning or historical copying
process follows from the conditional scores.

## Audit and closure

**FUSION_EDIT_PAIRS_OPEN**, independent AUDIT_PASS at maximum difference
2.78e-17. Producer 61.2 seconds and auditor 62.2 seconds, both below
188 MiB. Two exact E008 TRAIN passes closed. No protected, historical,
raw or external input. The question was frozen without any E1861
reused outcome. [Protocol](../experiments/E1862_FUSION_WITH_LOCAL_EDIT_PAIRS_PROTOCOL.md)
and closure.
