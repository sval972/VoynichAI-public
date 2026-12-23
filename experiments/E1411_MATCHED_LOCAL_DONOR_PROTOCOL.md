# E1411 — Does a preceding same-length donor improve a local substitution forecast?

Cycle 68 block 1. Bounded decision packet:

1. Select a within-line, equal-distance donor comparison. A specified
   preceding-only one-substitution forecast gives more mass to spellings
   reachable from the preceding donor. A symmetric local vocabulary
   forecast gives the same weight to both donors. A following-only
   forecast gives the reverse direction. Use these as operational rivals.
2. Park new cross-line flank variants. E1294–E1295 already compared
   preceding versus following lines with matched pools.
3. Park another fixed-c allocation comparison after E1409–E1410.

E1336 compares recent with pooled earlier donors. E1369 targets the
site of substitutions in triads. E340/E346 and E996 constrain particular
causal models. The present outcome is a normalized local spelling
forecast with the two within-line donors balanced on distance and
length. No refitting of those closed variants.

Use E1165 strict TRAIN frames. A target and both donors must lie in
the strict interior after dropping the first two and last words. Use
literal lengths at least two. At symmetric distances one and two,
use the nearest distance at which the target and both donors have
the same literal length. Choose using only positions and lengths.
Keep exact matches and both-side matches as well as misses.

Each forecast charges target spelling given the length and the two
donors. The common baseline is an independent literal position law
fit on strict-interior words of the same length outside the query
fold, with half a count per alphabet character. The donor channel
changes exactly one literal character, drawing the position and its
replacement uniformly. Give the donor channel mass 1/8 and the common
baseline 7/8. Preceding-only, symmetric and following-only use the
preceding donor, average of both, or following donor, respectively.
Following words are retrospective controls. This conditional comparison
does not establish causal chronology, and a true copying process need
not satisfy this particular edit rule.

Joint support: 100 paired targets in 12 groups and at least ten
one-side-only one-substitution hits in six groups in each witness.
Gate before probability scoring. Equal physical-group bits per
target, 2,000 paired draws, seeds 1411000/1. A directional advantage
requires that same directional law to beat both the symmetric and
opposite law by >.01 bits per target with both lower endpoints
positive in both views. Otherwise UNRESOLVED. Report paired
directional hit counts and symmetric minus baseline descriptively.

One pass on each exact derived E1165 TRAIN frame per phase, four total.
The E1404 history receipts and E1165/E1294/E1393/E1404 records document
reuse and closed scopes. No original transcription, annotation,
protected data, images, external access or nested verifiers. Use
direct versus subtractive off-fold fitting and exact audit ratios.
Check matching, normalization and nonleakage on owned examples.
90 seconds and 4 MiB per archive. Preserve original partials and
retire unused passes.
