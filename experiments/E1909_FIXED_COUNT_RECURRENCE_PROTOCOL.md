_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1909 - Is the missing word count responsible for the novelty and recurrence gaps?

## Decision

E1908 finds different conditional inventory errors on the
same unspaced Voynich lines. The preceding-sign law makes
too many unfamiliar words, and the productive spelling law
predicts fewer than recorded despite coming close on exact
repetition. E1136 removes a repetition flag while supplying
actual counts, using different laws. Is having to infer the
count responsible for the E1908 mismatch? If so, holding the
count fixed should bring recurrence and novelty within the
prespecified tolerances under the same model. If the mismatch
survives, giving the count alone is insufficient for these
laws. This isolates one information change before considering
any new page-wide vocabulary or learned mixture.

## The one information change

Use one producer and one auditor pass on the exact E008
derived TRAIN archive, after reconciling the UNKNOWN history
with E008, E1122/E1136 and E1900/E1906/E1908. Use the same
strict groups and word spellings separately in ZL and IT.
Keep raw and protected material, images, historical sources
and all prior exact pass scopes closed. No retry or backfill.

Reuse E1908's fitting logic, including WIDTH, BEFORE and SPELL.
Each model's existing word and continuation factors are
identical. For a held original unspaced string, sum only
partitions with that line's recorded word count. The actual
count is deliberately supplied to all three for this ablation.
The positions of the recorded cuts, actual widths of individual
words and word identities remain hidden. Charge the same
normalizing mass for the exact count as the mathematical
conditioning event. Report the conditional and unrestricted
complete scores separately, and the surprise of the count
under the unrestricted distribution.

From the original unconditioned partition graph, first make
the transition choices sum to one using the suffix mass at
each node. Propagate count polynomials through these choices.
The producer combines unconditioned prefix and suffix count
weights to compute word occurrences. The auditor propagates
visits to node-and-count states under the conditioned choices.
Use normalized binary64 arrays and refuse count support at or
below 1e-200. A short direct enumeration exercises several
counts, including forced paths. Require character and exact
word-count conservation to numerical tolerance. Full-size
invented phases and the audit must pass with the same installed
NumPy version before real input can enter.

## Evidence rule

Use the E1908 expected cross-line match rate and expected
unfamiliar fraction, the same support limits and same folds.
Novelty is defined by the unchanged off-fold literal stock.
Give each physical group equal weight. Keep the identical
2,000 group draws and single-group deletions for comparability.
Both metrics must lie within their original margins, 1 per
thousand pairs for recurrence and .03 fraction for novelty,
at the point and in every deletion and interval, in both
transcriptions. Report each law meeting that two-metric rule,
any reliable departures beyond a margin and all open results.
The supplied count matches by construction and cannot carry
the outcome. WIDTH is the same known weak baseline.

At closure use the checksum-bound E1908 numerical result
for identical fits, geometry, observed moments and unrestricted
log-score checks, and for descriptive paired changes in
for the comparison. A change from the unrestricted model
identifies the effect of this count information within each
model. It leaves production of characters, counts and
historical interpretation outside the claim.

Run locally. Expect four minutes per phase or less, with
a 300-second and 512 MiB hard cap, at most 4 MiB of output
and a durable checkpoint after each fold. Preserve incomplete
