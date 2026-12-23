# E1580 — Recurring lexical order at fixed inventories and scaffolds

Can the same two separated words recur in a consistent order beyond each word's
ordinary tendency to occur earlier or later? The
[decision packet](20261107_NONADJACENT_ORDER_DECISION.md) reconciles adjacent
word-pair studies, word loops and q/y-state ordering. This test distinguishes
specific recurrent pair order from an additive rank and a no-lexical-order
reference. No meaning, language or original writing direction is assumed.

## Inputs and exact conditional observable

Use exactly one fresh pass per phase on each E1165 strict TRAIN frame and the
E1570 canonical grouped-count rule bundle. Verify SHA, TRAIN and original fold
roles, both source identities and expected totals. No prior phase rerun, role
reassignment, raw transcription, protected data, image or external access.
Keep the two witnesses separate. Retain all 2,257 rows and 17,676 tail words.
Omit manuscript word one. Hold the first retained and final word fixed. Within
each line condition on the complete interior wordbag and the ordered scaffold
of literal EVA length, canonical grouped length, leading q and terminal y.

Take every distinct pair of interior spellings more than one insertion, deletion
or substitution apart and with different q/y-stripped cores. Label its two
types a and b in lexical order. Consider every one-a/one-b labeled occurrence
combination. Predict which is first given that at least one slot lies between
them. Adjacent cases are retained as counts but are outside that conditional
direction event. No candidate pair is selected by the observed direction.

SCAFFOLD computes the exact probability by counting ordered slot pairs of the
two prescribed classes separated by at least two slots, keeping both direction
counts. In a common class these are ordered draws without replacement. In
separate classes the two slot draws are independent. Conditional on separation,
the odds are the ratio of the two counts. This is the marginal of a uniform
permutation in each fixed scaffold class, including duplicate occurrences.
Where an orientation is forced, all three laws assign probability one to it.
No clipping or loss floor. This predicts a marginal pair direction. Pair events
overlap, so their scores are not a normalized probability for a whole line.

## Models, gate and verdict

RANK adds a fitted scalar for each first word and subtracts the scalar for the
second word on the log odds scale. This is a transitive lexical offset to the
scaffold. Fit with binomial pooled occurrence weights and a Gaussian ridge
penalty of `4*r*r/2` per scalar, using only the other four physical folds. The
convex fit uses the analytic Lipschitz curvature bound, 2,000 iteration limit
and maximum absolute gradient 1e-7. Out-of-stock ranks are zero. PAIR starts
from the same rank and fits one residual log odds per unordered pair, with the
same ridge penalty per residual, using fixed 48-step scalar bisection. Require
at least four informative training occurrences in at least two physical groups
for a residual. Unsupported residuals are zero. No target fitting, rank or
penalty grid, or pooled-versus-group reweighting after outcomes.

Before scoring either witness, require full observed scaffold coverage and at
least 100 actual nonadjacent, scaffold-mutable occurrences of residual-supported
pairs in at least 15 evaluation physical groups and 20 distinct pairs in each
witness. Nonadjacency and fit support are independent of observed direction.
On refusal preserve row identities and aggregate support without effect scores.
Primary cohort contains exactly those repeated occurrences. Secondary all-mutable
scores keep the zeros from missing residuals. Report all three log score
contrasts in bits per occurrence with physical groups weighted equally. Use
2,000 fixed-score paired group resamples with seeds 1580000/1680000. Pair-specific
order requires gains over both rivals of more than .01 with positive central
95% lower endpoints in both views. Rank is predictive if it meets the same
gain over SCAFFOLD and the PAIR-minus-RANK upper endpoints are below .01 in both.
Otherwise unresolved. Group uncertainty omits refitting and adaptive selection.
The verdict is conditional, and supplies no full production or meaning claim.

## Execution and audit

Owned exact orbit enumeration, transitive and cyclic known answers, IID and
unseen-pair refusal, admitted/refused full selector, and saved complete audit
candidate controls pass. Independently enumerate position pairs in the auditor
and reuse the same qualified convex fit. Separate grouped-count encoders and
bootstrap paths. Exact nonfloat fields and 1e-10 float comparison. Negative
and zero group tally diagnostics use an absolute 1e-10 band prospectively. The
scores and decision retain their specified thresholds and raw floats. Store
the completed audit candidate and hash before comparing it with the producer.
If verification fails, preserve the candidate and failure without a rerun.
One documented serialization-only verification correction is available only
on retained complete outputs, with no access, tolerance or threshold change.

Expected local CPU 1–3 minutes per phase. Hard 300 seconds and 512 MiB, up to
16 MiB retained result per phase plus 4 MiB progress. Same committed freeze for
both phases, exclusive source journals and per-witness checkpoints. Both
bounded preparations complete. No native rerun or follow-up scope rescue.
