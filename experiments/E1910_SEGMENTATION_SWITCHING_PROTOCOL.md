# E1910 - Does repeated-word structure require sharing a segmentation rule across lines?

## Decision

E1908 finds opposite novelty errors from the before-cut and
spelling laws when the count is hidden. E1909 brings spelling
novelty into tolerance by supplying the count and leaves
recurrence unresolved in one witness. E1900 and E1901 find
that multiplying spelling by an edge factor or adding global
word frequencies worsens complete partition forecasts. A
different explanation is that the text switches between two
existing spacing patterns. E1528 and E1893 motivate comparing
the scale of sharing. They use different laws and supplied
word information. The new test asks whether the two modes
can jointly match counts, unfamiliar words and repeated
words without receiving any line's true count.

## Matched models

Use one new producer and one auditor pass of the exact E008
derived TRAIN archive. The exact hash history returns UNKNOWN.
Reconcile it with E008, E1528/E1893 and E1900/E1906/E1908–09.
Keep the same strict leaves, original development folds,
literal codepoints and separate ZL and IT fits. No added
source, raw material, historical text, protected data or images.
Historical exact passes remain closed. No retry or backfill.

Reuse the exact E1908 BEFORE and SPELL posteriors for each
original unspaced line. Let a single weight in [0,1] choose
BEFORE rather than SPELL. In LINE, draw that mode independently
for each line. In GROUP, draw one mode for the entire physical
group, then draw its line partitions independently conditional
on that mode. Thus each individual line has the exact same
marginal posterior under both designs at a shared weight.
No test word count, cut, positions or vocabulary enter either
law. The mixture is a conditional probability law on partitions
given the ordered strings, with the weight held constant
across both witnesses and all physical groups. This is an
existence test across weights, not a weight fit or a complete
letter generator.

## Moments and decision

Use E1908's three metrics, support and equal physical-group
weights. For expected unfamiliar counts and total words,
both mixtures interpolate linearly before taking ratios.
For expected cross-line repeats and word pairs, GROUP
interpolates the two same-law products. LINE additionally
uses the two cross-law products. Save these new cross moments,
the exact line-pair denominators and per-line score values.
Use prior E1908 output only at closure to verify the filter,
observed moments and same-law endpoints.

For each family, require one common weight that brings
count, novelty and recurrence within .25 words per line,
.03 novelty fraction and .001 matches per pair in both
witnesses. CAPACITY requires an explicit witness at the
point and every single-group deletion. POINT_ONLY records a
point witness without a deletion-stable witness in the
bounded search. EXCLUDED requires a certified cover of the
entire [0,1] interval by boxes that each miss at least one
point criterion. Other cases stay OPEN. If only one family
has a witness and the other is excluded, the summaries
separate those families for these observed data. If both
have witnesses, matching these summaries cannot choose
the sharing scale. Report the same weight applied to the
other family and the proper complete-group likelihood
at any found witness. Those scores are descriptive because
the weight was selected for observed joint calibration.

Enclose each rational group metric by the ratios of its
positive-denominator Bernstein coefficients on each interval.
Bisect with the de Casteljau rule. Inflate each aggregate
bound by 1e-8 in its metric's units and use the same guard at
witnesses. Search deterministic left-first boxes up to depth
14 and 8,192 boxes per family. Report exclusions and unresolved
boxes, with no stronger inference from timeout or limited
resolution. Group deletions and finite exposure are part of
the claim. No bootstrap or confirmation claim is attached to
an adaptively located capacity witness.

## Qualification and compute

Qualify exact posterior expected occurrences, both mixed
products on an explicit different-alphabet example, a positive
continuous witness, and an excluded box. Require both full-size
invented finalizers before consuming real data. Use local CPU,
expected under four minutes per phase, hard 300 seconds and
512 MiB with 4 MiB of outputs. Keep checkpoints after every
fold and interval search. The joint capacity comparison leaves
physical segmentation, historical mechanism and language open.
