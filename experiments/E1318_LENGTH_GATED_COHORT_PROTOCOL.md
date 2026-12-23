# E1318 — Can word lengths supply useful spelling cohorts?

4 November 2026. Cycle 49 block 3. Prospective TRAIN comparison.

E1316 found that distinct leaf profiles improve spelling prediction
even when exact word lengths are supplied. E1317 found that the
recorded Currier categories recover most of the point gain. Test
whether the same observed word lengths can supply a useful cohort
partition without giving the predictor the target annotations.
A length-linked spelling distinction predicts a gain from the
length partition. Information in the annotation beyond length
predicts a residual advantage for the annotation partition.
E1155–E1158 predict lengths as outcomes. They do not use lengths
to construct groups for a spelling prediction. Preserve those
scopes. Park alternate thresholds, clusters and metadata partitions.

Use the two phase-matched E1317 scalar outputs, one per phase.
The bounded hash lookup and E1316/E1317 closed provenance bind
the exact source. The records contain original folds, length and
spelling log probabilities, prior and reference annotation cell.
Keep 2,257 lines and all 88 witness-specific groups. No new fit,
source text, metadata frame, external access or protected data.
The fixed component profiles originally used annotations in TRAIN.
The new partition only receives the target group's length logs
and its fold's prior. Annotation values enter only the reference
comparison and descriptive agreement count.

For each leaf, choose the higher of log prior plus log probability
of the exact length vectors under profiles A and B. Assign exact
ties to A. Within each original fold, LENGTH shares one latent
profile among leaves assigned to the same bin. It integrates both
possible profile classes with the original prior within each bin.
COMMON shares one profile for the whole fold. ANNOTATED is the
original E1317 Currier partition, including singleton uncertain
labels. Include all groups in every model, and allow a one-bin
fold to reduce to COMMON. Compare conditional spelling log
probabilities with the same mixture quotient as E1317. The
partition is fixed for each supplied length observation, so each
conditional spelling law normalizes even though LENGTH's partition
depends on lengths. This is not a joint prediction of the lengths.

Verify original points, exact records and at least three groups per
fold in each view before scoring. Report bin sizes and agreement
with known annotations descriptively. Primary ANNOTATED minus
LENGTH uses pooled bits per noninitial word. Use 2,000 paired group
draws within original folds, seeds 1318000/1318001. A clear
annotation advantage requires both means above .01 and lower bounds
above zero. LENGTH is sufficient at the margin if both primary
means and upper bounds are below .01 and LENGTH beats COMMON by
more than .01 with positive lower bounds in both views. Otherwise
unresolved. Do not choose a threshold from spelling scores.

Verify length-only assignment, proper conditional normalization,
singleton and one-bin identities, paired resampling and original
points. Reuse alternate mixture arithmetic for audit. Expected
under one minute and 8 MiB per phase. Caps 300 seconds and 32 MiB.
Two derived TRAIN passes total. Preserve original failures.
