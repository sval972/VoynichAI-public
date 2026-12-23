# E1327 — Common fitting locations shrink the witness-model difference

4 November 2026. Cycle 51 block 2. Freeze `a2e2e8d892`.
Outcome `ATTENUATED_WITHIN_MARGIN`. Independent `AUDIT_PASS`.

## Plain-language account

The models trained on IT originally favored detailed continuation more
than those trained on ZL, even when they scored the same lines. We tested
whether the difference would survive if both families learned from the
same manuscript locations. We kept the text of each transcription
separate. For each held-out group, models learned only from locations in
other folds. The four comparisons scored the same 679 locations.

The fitted-model difference fell from about .38 and .37 bits per line to
about −.03 under both observed transcriptions. Both uncertainty ranges
for the remaining difference fit inside the preset ±.15 margin, and both
reductions were positive. This supports a training-population explanation
for the earlier fitted-model difference within this comparison.

The intervention also reduced the amount of fitting text and handled
one differing class assignment, f116, by treating that group as unknown
for both families. Those changes cannot be separated by this experiment.
Next check whether replacing shared fitting lines with IT-only locations
can restore the continuation advantage when each group contributes the
same number of lines and class assignments stay fixed. No historical
cause, decipherment, or intermediate breakthrough is established here.

## Frozen results

The matched cells are continuation minus onset in bits per shared line,
weighted equally across the 43 physical groups. Negative favors onset.

| Common-location fitted models | ZL observations | IT observations |
| --- | ---: | ---: |
| ZL | −.060615 | −.161229 |
| IT | −.090780 | −.190198 |

| Observations | Original IT-minus-ZL fit effect | New effect and 95% group-resampling range | Paired reduction and range |
| --- | ---: | ---: | ---: |
| ZL | .381127 | −.030165 [−.123958, .059180] | .411292 [.095807, .700711] |
| IT | .367203 | −.028969 [−.144653, .109625] | .396172 [.071565, .683366] |

Nine and ten groups respectively had negative paired reductions and remain
in the record. The crossed observation effects remain uncertain. All 679
query locations and their denominators match E1326. Known class support
exceeded the registered minimum in every excluded fold, with 17–22 A
groups and 11–13 B groups, each spanning four original folds.

## Verification and closure

Both paths independently rebuilt the ten original other-fold GLOBAL
snapshots, twenty FULL class snapshots and ten exact A/B priors before
new fitting. The audit checked all new saved role-weight gradients and
independently reconstructed the hybrid rows and probabilities. The
matched family priors were identical within each fold. No query class
labels entered the scores. Thirty-seven source-free checks passed.

Producer time was 55.35 seconds and audit time was 40.88 seconds.
The compressed numeric aggregates total 592,358 bytes. All ten exact
derived TRAIN passes are closed. No original annotation source, raw or
protected material, image or external source was used. Weekly account
allowance measured 48% used and 52% remaining. The secondary limit was
unavailable.
