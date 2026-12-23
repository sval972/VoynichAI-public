_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1653 — Compare homogeneous adjacency with uniform multiple-stretch masks

## Input and complete model

Use only pinned E008 strict derived TRAIN once per phase.
The checksum lookup is UNKNOWN. E008, E1621 and E1651
document identity and scopes. Omit actual manuscript word
one, retain original line identities, physical folds and
raw, image or outside access.

For a word of literal length L and recorded role, mark each
i/e position as occupied and retain its binary mask. Let K
be the occupied count and R the number of maximal occupied
stretches. Fit the same positive K distribution in all laws
outside the query fold with eight uniform pseudo-events
over K=0 through L. For each L, role and K with K>0 there
are choose(K-1,r-1)*choose(L-K+1,r) masks with R=r. There is
one mask with K=0. The fits give the actual query only L
and role.

UNIFORM draws a mask uniformly given K. ONE and CHAIN use
the same fitted probability of R=1 for each L, role, K>0.
Add eight pseudo-events with the uniform probability of
one stretch. All masks with one stretch have equal weight.
For K with only one feasible R all laws coincide.
ONE is uniform across all masks with R>=2. CHAIN gives
a mask weight exp(t*(R-1)), so each additional stretch
has a constant odds factor at fixed K. Fit t by matching
the common one-stretch probability exactly to 1e-12 using
bounded log-domain bisection. Normalize the multiple
stretch tail with the same fitted factor. Keep all
probabilities positive and exact support.

## Frozen comparison and resources

The primary cohort includes actual R>=2 and L,K with at
least three possible values of R. Supply actual K and
the multiple-stretch event for this conditional comparison.
Normalize the entire tail under each rival. Require at
least 35 such masks in 10 groups in each view. If either
misses, retain support and geometry only. Otherwise compare
CHAIN and ONE on complete conditional masks with equal-group
bits and 2,000 paired draws at 1653000 plus view index.
A joint preference needs >.05 bits and lower endpoint
above 1e-10 in both views, with symmetric negative criteria.
UNIFORM and ONE are identical on the primary conditional
event. Report unfamiliar literal forms descriptively.

Also score all complete masks after summing over the shared
K choice and report zero, one, two and at least three stretch
rates and mean R per 1,000 retained words. All actual masks
are retained. One and chain share the zero, one and combined multiple
geometry totals by construction. Two versus at least three
can differ.
The descriptive rate panel requires all four categories
and mean within five in both views. No physical unit,
causal order, language or reading inference.

Qualify the mask multiplicities and exact combinatorial
normalization against exhaustive small masks, one-stretch
calibration, stable large-length cases, group exclusions,
actual gzip JSON Lines, support refusal and complete
audit retention. No giant decimal exact aggregate fields.
Expected under 30 s per phase. Hard caps 180 s, 512 MiB,
16 MiB final and 4 MiB progress. Two exact derived TRAIN
passes. Preserve first failures and retire unused passes.
No retry, source, margin or cohort expansion.
