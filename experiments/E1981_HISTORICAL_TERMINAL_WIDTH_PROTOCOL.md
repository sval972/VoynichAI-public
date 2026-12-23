_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1981 - Terminal width compensation in paired historical writing

## Question

E1980 finds a final-width compensating association in both
Voynich transcriptions under exact page, word count and ordinal
width stocks. Does the same conditional association appear in
known written language, and is it stable when annotated marks
are expanded without changing the lines? E013/E014 measured
word and edge properties. E1201 studied positional forecasts.
E1973 compared edits on narrower familiar word pairs. These
do not answer the terminal dispersion question.

Lower dispersion in both historical forms is evidence of
compatibility with known writing under both representations.
Weaker compensation after expansion favors sensitivity to
this editing operation over stability at the fixed margin.
The opposite shift is a separate outcome. This experiment
cannot attribute the Voynich effect to abbreviation.

## Frozen input and population

The sole source is the E013 derived paired archive,
`data/processed/E013/v1/aligned_records.jsonl.gz`, SHA256
`3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d`.
0.9.9, Menota, CC BY-SA 4.0. Its literal history returned
UNKNOWN_IN_INDEX_COVERAGE. Reconcile E013, E014, E1201, E1774
and E1973. Earlier exact sessions remain closed. Two distinct
new logical passes are one producer and one auditor. No raw
edition, other archive, manuscript corpus, image or network.

Retain each archived source record's actual page and line
event, original position and disposition. Verify literally
aligned marks and unchanged portions in each accepted
record. Keep lines with four or more original word records
for which every archived record is accepted. Any excluded
record makes its attached line ineligible. Records lacking a
complete event address stay outside analysis and are counted.
Complete refers to the attached editorial word records, and
does not imply a complete photographic measurement. Drop the
first record after eligibility. The two forms use exactly the
same source positions. Preserve original historical page
events separately, with no joining on a printed label.

## Frozen calculation and decisions

Within original page event and exact original word count K,
use E1980's ordinal stock and strict shared mobility. Keep a
stratum only if both forms have at least two lines, two
variable noninitial interior columns and a variable last
column. Use no spelling or width thresholds. The terminal
component is twice the centered cross product of the
observed interior sum and final width, divided within each
page by total independent ordinal dispersion over the same
supported strata. Page-event weights are equal. Record body
and total components descriptively without a new decision.

The conditional terminal null holds each whole observed line
interior fixed and permutes final widths uniformly among
their original strata. Run E1980's exact rank with 1,999
fixed permutations, seeds 1981010 and 1981110. Report 2,000
fixed group resamples and all deletions. Seeds 1981000 and
1981100 for final, plus offsets 2 and 1 for body and total.
Use common-support paired page estimates for expanded minus
abbreviated with seed 1981200.

Require at least 100 eligible lines across 25 page events.
For inference about expansion itself require 100 of those
lines in 25 page events with an explicitly marked changed
noninitial record. The final-direction rule is below -.10
at the point and all deletions, group range below zero and
rank <= .05. LOWER_BOTH, FAC_ONLY_LOWER, DIPL_ONLY_LOWER or
NO_ROBUST_LOWER describes the two forms after support.
For the paired difference, exceeds +.10 with the same point,
deletion and group-range rule is WEAKENS. Below -.10 is
STRENGTHENS. EQUIVALENT requires point, range and deletions
within ±.10. Otherwise OPEN or UNASSESSABLE. Keep the two
decisions separate.

The actual edition retains scholarly segmentation, and the
views share the same historical layout and source. Codepoints
do not measure ink. A negative or inconclusive result in one
edition cannot establish Voynich specificity. A positive
historical component constrains interpretation without
establishing any Voynich reading, writing system or cause.

Verify exact width and marker projection, matching source
line identities, exclusion of incomplete records, and
planted compensation with a paired expansion shift. Run
both full invented phases and test frozen dispatch without
opening the historical payload. Expected local runtime
under two minutes per phase and under 8 MiB total artifacts.
Hard 240 seconds per phase, 512 MiB, 4 MiB result and 1 MiB
progress. Checkpoint each page and every 100 draws. Preserve
started-phase failures and retire the remaining exact scope
on failure. No native retry or backfill.
