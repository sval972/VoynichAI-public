_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1338 — Is the fixed-rate exact-reuse gain also present in known writing?

4 November 2026. Cycle 53 block 3. Prospective historical control.

E1336 showed that a fixed low-probability route reusing an earlier word
improves Voynich spelling forecasts. Test whether the same rule also
If it does, a positive reuse gain by itself cannot discriminate a
special Voynich production mechanism. A clear absence in this control
would narrow the comparison to this source and recipe. E1292/E1293
studied earlier-page variants and their limited overlap. E1265 and
E1280 validated the conservative runs for other predictions. This
experiment concerns exact same-length reuse within the current run.

## Common model and comparison

Use both original E1165 frames, matched at the 679 E1336 TRAIN locations,
and the archived E013 aligned records and conservative runs. Retain the
original FAC and DIPL readings separately. Never join across a run gap.
For both corpora omit the first recorded word of each admitted line
or run. Historical runs are observable excerpts, so their starts
need not be original line starts. Keep all alignments and exclusions
in the accounting. No source retrieval or new edition.

Use one common baseline architecture in each reading, fitted only
outside the target's original physical fold. Given length, predict
the first sign from the preceding word's last sign and subsequent signs
from a first-order within-word model. Use fixed half-count smoothing
over the fitting alphabet plus one escape outcome. Distribute the
escape probability uniformly over unseen Unicode scalar values. The
escape context pools unseen inputs only. Original words and donor
identity use literal codepoints. Use the same 1/128 occurrence-weighted
same-length POOL law as E1336. This common baseline differs from the
original Voynich CHOICE fit, which has no historical counterpart.

Compare only common support. Stratify eligible targets by exact length,
same-length donor count (1, 2, or at least 3), and prior mass on the
distinct donors under BASE (below .001, .001–.01, .01–.1, or at least .1).
These bins depend on the prefix and given length before the target is
scored. Keep cells represented by at least five targets in each of the
four readings. Require at least six cells, 150 targets and ten physical
groups or pages in every reading. Otherwise report unassessable and stop.
No cell merging or support rescue.

Score complete spellings. Standardize over equally weighted common cells,
with fixed per-target weights equal to inverse cell count within each
reading. Use 2,000 physical-group bootstrap draws, seeds 1338000 through
1338003 in ZL, IT, FAC and DIPL order. Keep original cell weights fixed
and normalize their sum per draw. Report central linear 95% ranges and
unmatched counts. A known-writing gain requires both historical means
above .005 bits per target with positive lower limits, and the same
positive gain in both Voynich readings under this common baseline.
If both historical ranges lie within ±.005 and both Voynich gains pass
the positive rule, report equivalence to zero in this control only.
Otherwise unresolved. The readings within each corpus are related.
There is no language ranking or claim of specificity across genres.

## Sources and limits

Four SHA histories are unknown within bounded index coverage. Reconcile
with E013, E1165, E1265 and E1292/E1293. Each phase may read each exact
derived input once. No raw XML, raw transcription, protected material,
image, annotation source, network or nested verification. Audit counts,
probabilities and standardization independently. Qualify with owned
data. Local CPU, expected under two minutes per phase, 300-second and
32 MiB caps. Preserve failures and retire unused passes. Save only
support, numeric aggregates and aggregate exclusion counts.
