# E1399 — Can earlier lengths or line position predict the full order?

Cycle 65 block 4. Freeze before reading the sealed numeric TRAIN archives.

## Decision

E1398 did not resolve a single length-return statistic. A second-order law
can favor other three-length patterns. A positional law can favor specific
length transitions early or late without using two previous lengths. Compare
the two as normalized predictions of the complete order against a stationary
first-order reference. E1397 preserved half inventories, E1188 scored an
effect on stopping, and E1264 used literal word pairs with lengths supplied.
Park additional single motifs and changes to the E1398 selection or verdict.

## Frozen conditional models

Use E1397 numeric interior lengths and E1398's exact directed transition
classes and queue cap. Omit first, second and last words as before. Check
every original identity, bound, class size, and return histogram. Score all
classes with more than one distinct sequence, including classes where the
return count was constant. Literal is primary. Grouped units are a separate
representation check. No unobserved segmentation or new manuscript access.

For each query fold use all eligible fitting interior sequences of length
at least three from the other folds, including constant and over-cap classes.
For target index i>=2 in a sequence of n
lengths, count the previous length b, second previous length a, and target
c. EARLY means i<floor(n/2), otherwise LATE. Use the same training events for
all three tables. BASE is the b-conditioned distribution on lengths 1–64
with half-count smoothing. TRIGRAM fits c given (a,b), and POSITION fits c
given (b,half), each with 20 pseudo-events distributed as BASE given b.

The BASE weight of the entire candidate sequence is constant over its class
because all directed pair counts are supplied. UNIFORM therefore gives each
candidate equal mass. For TRIGRAM and POSITION multiply each candidate's
BASE weight by the product of its model-to-BASE ratios at indices i>=2.
The first transition keeps its BASE factor. Normalize over the exact class.
These are probabilities of the full order given the class, with no supplied
target trigram or scoring-fold counts. Fit no parameters to held-out scores.

## Support and decision

Require 30 mutable lines in at least ten groups and all five folds, per
witness, before fitting. Apply the joint gate separately per representation.
Score equal-group bits per mutable line, with 2,000 paired group resamples,
seeds 1399000/1 literal and 1399002/3 grouped. A model wins if it exceeds both
rivals by more than .02 bits and both lower bounds are above zero in both
views. Otherwise UNRESOLVED. Retain all contrasts and exact class sizes.
Treat absolute line score differences within 1e-10 bits as ties. A winner
would constrain these fixed conditional laws, with no general sufficiency,
physical writing direction, language or meaning inference.

## Verification and scope

Two passes per phase, one on each corresponding E1397 and E1398 numeric
archive. Reuse forward and reverse path enumeration. Producer uses direct
off-fold counts and normalized log weights. Auditor uses total-minus-fold
counts, exact rational path weights, and independent resampling. Verify the
stationary baseline cancellation, exact normalization and planted opposing
preferences on invented classes. Retain identities, scores and counts without
spellings. Cap phases at 90 seconds and 4 MiB decoded per input and output.
Preserve original partials and retire unused passes after failure. No original
frames, raw, protected, external, images or earlier verifier access.
