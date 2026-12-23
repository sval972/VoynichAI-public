_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1801 — A bound for arbitrary allocation within one-sign families

## Decision and exact sources

E1800's fixed productive-family allocation misses every full
comparison, with mixed deletions. That result might come from the
chosen allocation. Replace it with an outer bound covering arbitrary
state masses and word distributions within the same one-site
families, provided the overall fitted word marginal is preserved.
E1797 leaves broader static vocabularies open. E1799 constructs
disjoint links in EVA under the same observed rate targets.
Park additional fixed scaffold weights and new source acquisition.

One exact E008 derived TRAIN and one audited E1798 authored
archive pass per phase. Both exact histories UNKNOWN in coverage,
reconciled with E008, E1588, E1777, E1797–1800. Keep the E1798
observed counts, same support, same original word laws and separate
EVA and STA1 representations. Recompute the off-fold independent
coefficient and verify it equals the archived coefficient in every
image or external access. No native retry. Source-free qualification
may use existing code on invented material.

## Model class and necessary limits

A shared static state can draw any word distribution from any
subset of a one-sign family. Its family consists of the optional
short form and all forms obtained by inserting one sign at the same
site. All distinct forms in a family are one edit apart. A singleton
is permitted. Verify the fixed atom maps and refuse collisions.

Let k(w) be the largest eligible family containing w. Any state
supported on a family of size k has exact-pair probability at
least 1/k. This is at least the state average of 1/k(w).
Averaging over the states while preserving the fitted marginal p
gives the repeat floor L = sum p(w)/k(w). The independent exact
rate is another lower bound by convexity. Use the larger floor.

In the scaffold component the exact and edit pair rates sum to one.
If the edit pair rate is r, the double-edit rate is at least r²
and at most r. The lower bound follows by applying the square
inequality to the edit chance conditional on the state and
center spelling. The upper bound follows because two edits
require one edit. Thus give the scaffold any r in [0,1−L]
and any double-edit rate between r² and r. Allow arbitrary
mixtures of this relaxed component and the original independent
component per group-role-class. Each actual component preserves
the same p. The relaxed region can include unattainable points.

## Exact certification

Use E1799's pair tolerances .005 and double-edit tolerance .001.
Check the same full and group-deletion panels. A local solver can
nominate a separating direction using two endpoints for pair
rates or 16 equal subdivisions for the double-edit curve. Those
points nominate directions only. For certification, maximize the
linear form over the entire continuous relaxed region exactly.
With a nonnegative double-edit coefficient use the upper line
and one endpoint. With a negative coefficient use the lower
quadratic and its clipped vertex. Include the independent
vertex and its exact half-unit rounding allowance. An exact
gap above 1e−9 establishes separation. Reuse a full-panel price
for a deletion when it certifies, with one new nomination if
needed. Preserve failed nominations and absence of certificates.

Report a pair obstruction separately from a joint obstruction
where the pair projection is not excluded. Require some exact
obstruction in every full and deletion panel for the robust
joint outcome. An open bound means no certified exclusion and
does not give a valid static word generator or a held forecast.
This family does not cover latent states spanning multiple sites
or components that separately change the word marginal.
Nothing here assigns historical sounds, language or meaning.

Qualify exact family support, interior and endpoint extrema,
known pair and joint obstructions and an open case, and both
invented source phases. Use the pinned existing solver runtime.
Expected under two minutes and 16 MiB per phase, hard 180
seconds and 512 MiB. Source-free preflight, fold checkpoints,
exact pass accounting and preservation of original partials.
