_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2054 — Matched follower ending calibration on recorded expansions

## Inputs and line rules

One new producer and one auditor pass each on two derived historical
E013 files, with no other inputs.

- data/processed/E013/v1/aligned_records.jsonl.gz, literal SHA256
  3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d.
- results/E013/v1/runs.jsonl.gz, literal SHA256
  654a1961b45e8bf9e6caf771cde5350b5d2da0642bb71712d09841ffa382057f.

Both literal histories checked before registration. Each returns
UNKNOWN_IN_INDEX_COVERAGE. Manually reconcile E013, E1265, E1826,
Wormianus edition, Karl Gunnar Johansson, Menota 0.9.9, CC BY-SA
4.0. Keep every previous scope closed. This distinct study uses no raw
edition, any other prior result payload, Voynich text, image,
protected data or external access.

Verify the original conservative run join by all accepted and
excluded dispositions, exact form reconstructability, record
identity, source order and matching page and line events. Reconcile
59,158 accepted, 4,068 excluded, 11,347 runs and 123 original
page events. Following words must be original successors in the
same original conservative run. Punctuation and explicit barriers
can break a run within a line. Never bridge across those gaps.
One in-memory projection of the checked alignment identifies the
full E2039 set of 9,231 exact one-for-two marked shorter occurrences
with no insertion-compatible relation. Both phases use the same
loaded bytes for that check.

## Matched comparisons

A query is one exact marked shorter occurrence. It supplies the
original written word, annotated expanded form, and the original
written successor where valid. Donors are longer written words of
the same literal page and a distinct original line event, with one
additional codepoint, identical flanks after a one-for-two replacement
and no possible single insertion. The donor's written form allows
matching geometry. Its recorded expanded form supplies the truth
label, equal or different relative to the query's recorded expanded
form. Written exact matches to the query's expansion are documented
separately. An equal expansion can reflect a homograph or editorial
convention.

The context indicator is equality of the final recorded codepoint
of the two written follower words. This corresponds to E2053's
simple follower cue. The matched context opportunities are within
the same shorter query, donor first/later run position and exact
donor follower word codepoint length. Query status and original
roles are always held. For a donor whose original successor is
missing, keep the exclusion. Keep same-line exclusions, unmatched
roles and lengths, and queries with only one expansion class.
Avoid any type-level monosemy restriction, page-half frequency
matching or full-neighbor fit from E1826. This is occurrence-level
calibration for explicit marked changes in one edition.

For each cell containing both classes, give both the lesser
candidate count as its weight. Count every original donor once
per query within its class. First average each query's weighted
agreement, then give queries equal weight within page and pages
equal weight across the corpus. Measure the agreement difference
for same versus distinct recorded expansions in this conditional
design. Fixed donor prevalence, type heterogeneity and shared
contexts remain part of the sample. A row is informative when
there is an included cell with both agreement and disagreement
observed. Retain raw cohort and donor counts. No result is a
translation or test of native language.

## Frozen support and scoring

Gate on 100 matched queries in 25 original page groups and 50
informative queries in 15 pages. Use the fixed 2,000 page group
resamples, seed 2054000, symmetric .02 margin and every page deletion.
The mean and all deletions must clear the signed margin, with a
central 95% range wholly on the relevant side of zero. Equivalence
requires all measures inside the margin. Otherwise open, with support
failure separately unassessable. Earlier quoted literal match coverage
supplies no primary gate pass.

Producer uses focal context and longer spellings indexed by matching
flanks. Auditor checks literal geometry by width and a direct word
scan, with both conservative run reconstructions. Apply exact
rational per-page scores to an outward grid of width at most 10⁻¹².
Qualify whole signed invented results, width/role filtering, known
truth and source-blind launcher checks. Expect 10–30 seconds per
phase, hard cap 360 seconds and 768 MiB, 8 MiB decoded results and
1 MiB checkpoint ledger. Run locally, verify new outputs only,
preserve original failures and retire unused passes without retries.
Both actual source passes per file are unopened at registration.
