_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2050 — Frozen calibration of separate written-word sites

## Source and outcome

Use one new producer pass and one independent audit pass of
data/processed/E013/v1/aligned_records.jsonl.gz, SHA256
3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d.
Karl Gunnar Johansson, Menota 0.9.9, CC BY-SA 4.0. The literal SHA
history search returned UNKNOWN_IN_INDEX_COVERAGE before registration.
Manually reconcile E013, E1989, E2036, E2039, E2045, E2046 and E2049
for the archive and E2048 for the separate-word target. Keep all old
passes closed. No raw files, images, protected data, manuscript TRAIN,
other edition or network. Record source identities and counts.

Use E2039's frozen exact annotated changes where a single written unit
changes to two other units at a single position and insertion alone is
impossible. Retain all 9,231 decisions on 123 original page events.
The mark at position j and its actual longer spelling are the held
outcomes. Original lines and original page events are never joined
across boundaries. Consider separately written longer words on the same
page and a different original line. Require one additional unit and
identical flanks around one short unit, with neither emitted unit equal
to the removed unit. This makes the implied replacement-only site unique.
Retain one count per separate original donor occurrence and query
occurrence. No restriction on order, donor marker or line position.
The longer word's own expanded form is unnecessary and never consulted
for that role.

Record complete local literal match, same site with a different longer
form, and different site. Same spelling refers only to the query's
documented longer form and the donor's written form. Score the latter
two categories only, with lexical familiarity and the opportunity rules
below. First collect candidates and the full written law independently
of the outcomes. Use the held mark and longer form for partition and
scoring, including the same symmetric exclusion from both choices.

## Other-page opportunity reference

For each E2045 fit fold, estimate longer word page-incidence as the
number of fitting pages on which the original written form is observed.
Use only the recorded shorter layer of all accepted fitting records.
Do not fit any pair relation or mark frequency. Restrict the law for
each query to compatible longer forms with the same unchanged flanks, one
additional unit and pure replacement geometry. Exclude the literal
documented longer spelling from both the observed and fitted alternatives.
Each remaining observed donor must have appeared in fitting stock.
Sum fitting weights at each possible site and normalize. The reference
predicts the chance of selecting the actual marked site if a compatible
longer written word is drawn in proportion to its other-page occurrence
across pages. Common local topic and grammatical distributions remain
possible contributors to a difference.

For primary scoring require a familiar nonliteral local donor, at least
two sites of fitted nonliteral support and positive fitted mass at the
gold site. That gate removes cases with structurally forced agreement or
impossible true locations. Report their counts and all unrestricted
three-way local counts. The score is local correct-site donor fraction
minus the other-page chance at the gold site, each query given equal
weight within page and each page given equal weight. Retain the raw
numerators, both fractions, and exact per-page means. A singleton local
site is eligible when the reference offers multiple sites.

## Decision

Require at least 100 scored shorter occurrences in 25 original page
events. Use the established 2,000 page resamples at seed 2050000, 95%
range, every one-page deletion and symmetric .02 rate margin. Positive
requires point and deletion values above .02 with positive lower bound.
Use the symmetric negative and equivalence rules. Unsupported and open
remain distinct. A positive is evidence for excess positional agreement
in a repeatedly assessed historical edition. It establishes neither
shared meaning nor the prevalence of native abbreviation.

Use the existing source-checked receipt wrapper with a new output path.
Producer matches exact context via flank-indexed strings and subtracts the
query line. Auditor scans independent same-width candidates with direct
literal validation and sums other lines. Reconcile both implementation
paths on invented archives, including repeated words, a same-line false
positive, literal removal, unknown-to-fit donors and exhaustive small
strings. Preserve the original invented qualification failure caused
by the diagnostic expectation for an insertion-compatible donor.
Allow one local CPU execution of each phase, 360 seconds and 768 MiB per
phase, with page checkpoints, 4 MiB decoded result and 1 MiB progress.
Keep original partials, no rerun or backfill after an actual failure.
Verify completed results without another archive pass.
