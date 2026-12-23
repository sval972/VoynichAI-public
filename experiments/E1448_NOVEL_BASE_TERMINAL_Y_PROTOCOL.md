# E1448 — Does the following q predict terminal y on unfamiliar bases?

Cycle 75 block 4. Select a boundary cue that generalizes
across spelling types versus a cue explained by the exact types
seen in training. E1109 fixed the following remainder and
predicted q placement. E1378 predicted coupling within a word.
E1447 attempted fixed preceding-base reassignment and stopped
at its output cap. It stays closed. This study predicts y on
previously unseen preceding bases rather than comparing repeated
occurrences of the same base.

Use the separate E1165 TRAIN frames. For each ordinary within-line
junction, remove one optional terminal y from the preceding word
and one optional initial q from the following word. Exclude empty
remainders and keep original indices. Forecast the preceding y
flag. Both models know the preceding base's final literal sign,
both remainder lengths capped at five, and the following word
role (second, last, interior, second priority). Neither receives
the exact spelling or original unstripped lengths.

Fit on other physical-group folds. BASE uses the exact common
cell with half-count Bernoulli smoothing. Q adds the following
initial-q flag, shrinking to BASE with eight pseudo-observations
as in E1416. A preceding base is unfamiliar if no nonempty base
formed by removing an optional terminal y from any word in
the other folds is identical, including words at line ends.
The fitted data may contain related spellings. A query cell
is supported when each q flag has at least five off-fold fitting
junctions. Primary scores use supported unfamiliar bases only.
Report support for all junctions and descriptive scores on
supported seen bases, with no seen-versus-unfamiliar decision.

Require >=200 unfamiliar supported targets in >=15 groups
per witness, with >=30 occurrences of each y flag and >=30 of
each q flag. Group-weighted Q minus BASE bits per target with
2,000 paired resamples, seeds 1448000 and 1448001 and E1416
near-zero rule. GENERALIZES requires both means > .01 and
both lower endpoints positive. BASE_GAIN mirrors the negative
rule. SMALL_GAP requires both intervals inside [−.02,.02].
Otherwise UNRESOLVED, or UNASSESSABLE_SUPPORT at a gate failure.
A gain limits exact-base memorization as a complete explanation
for the cue. Related types, word selection and scribal roles
remain possible. The forecast does not establish writing direction.

Four exact derived E1165 TRAIN passes. E1404/E1447 history
and exact closures retained. No raw, protected, images,
annotation, external or nested historical runner. Audit uses
alternate stripping, subtractive fold counts, rational scores
and alternate bootstrap. Before source access verify known
examples and a conservatively sized invented output with 2,600
lines and 26,000 junctions through the archive serializer.
Retain the measured bytes, original indices, novelty and support.
90 seconds per phase, 4 MiB per archive. Preserve original
failures and retire unused passes.
