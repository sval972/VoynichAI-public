_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1973 - Paired edit types before and after marked historical expansion

## Question

E1972 separates substitution and length-changing near repeats
without giving the model target widths. Both types matter to the
observed shortfall of its tested copy and edit families. A
known representation choice could change the relative frequency
of these edit types without changing the underlying text.
E1602 establishes that abbreviating creates some one-edit pairs
within conservative runs. It does not give a complete matched
cross-line transition table. Test whether expanding marks moves
the balance of indels and substitutions in pairs from separate
lines. A competing stable account predicts practical equivalence.

## Source and protected boundaries

`data/processed/E013/v1/aligned_records.jsonl.gz` at SHA256
`3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d`.
Its literal history is UNKNOWN_IN_INDEX_COVERAGE. Reconcile E013,
E1774, E1602, E1940, E1960 and E1966 with their former exact passes closed. This prospective experiment permits one producer and one
auditor pass on the new computation. No prior result payload,
raw edition, Voynich, protected corpus, images or outside input.
Post-run anchor checks use published counts and source receipts.

Reconstruct the exact paired explicitly marked records under
E1774's projection and E1960/E1966's cohort. Keep the original
page event, first retained line event order and both exact forms.
Drop each original line's first record and require 5–12 Unicode
codepoints in both forms. Fit separate held-fold familiar repertoires.
Include only the identical paired source positions with words
familiar in both corresponding other-fold vocabularies.
Split by alternating retained line events and require two lines
per side. For each held parity count every pair of different
lines once. Preserve neutral role, original IDs and exclusions.
The parity ordering is a fixed observation frame.

## Frozen transition test

Classify each pair's spellings as EXACT, SUBSTITUTION, INSERT_DELETE
or OTHER independently for abbreviated and expanded. SUBSTITUTION
means exactly one different codepoint at the same width.
INSERT_DELETE means one codepoint can be deleted from the longer
spelling to recover the shorter spelling exactly. The algorithm
counts each physical pair once even if multiple deletions recover
the same string. Audit counts by independent pair enumeration.
Store each page's complete before-by-after table for all pairs
and for pairs touching a changed marked position.

Require support from at least 200 pairs in 25 page events that
touch a changed word and are one edit apart in at least one
form. All jointly familiar pair opportunities enter the rates.
The primary balance is indel minus substitution per thousand
such opportunities. Compare expanded minus abbreviated while
holding pair identities fixed. Apply equal page-event weights,
2,000 fixed resamples, seed 1973000 plus endpoint offsets
and all single-page deletions. An INDEL_RELATIVE_GAIN requires
mean and all deletions above 1, with lower range above zero.
The opposite rule gives SUBSTITUTION_RELATIVE_GAIN.
EQUIVALENT requires the primary and both edit-type components
to stay inside ±1 at point, range and deletions. Otherwise
report OPEN or UNASSESSABLE. Exact, substitution, insertion
or deletion, and total one-edit changes are separate descriptive
components with fixed ranges. No metric replaces the main balance.

## Resources and interpretation

Both whole invented paths must recover planted shifts from
substitution to indel. Retain all original paired and unchanged
dispositions. Each phase stops at 300 seconds and 512 MiB,
with 4 MiB result capacity and per-page checkpoints. Save
original partials and retire unused passes if a phase fails.
No retry or backfill.

These are single-codepoint operations in the recorded spellings.
They do not recover scribal production order or fix how signs
should be divided into physical units. One known edition can
calibrate specificity under this paired intervention without
establishing a Voynich abbreviation, language or reading.
