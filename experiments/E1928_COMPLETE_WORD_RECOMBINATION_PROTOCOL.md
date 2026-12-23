# E1928 - Full learned word identities versus recombined halves

## Decision

E1920 and E1923 generate substantially too few
repeated forms from strong sign laws. E1924 shows
recorded train boundaries improve complete unspaced
predictions over displaced boundaries. Does a
forecast improve when it can learn complete word
identities, beyond the information in their matched
left and right parts?

E1901 supplied true unspaced signs and found that
whole words hurt prediction of their cuts. E1165
compared a different latent-part sampler with
annotated histories, first-sign matching and count
information. Its recombination criterion missed.
This comparison charges complete glyph sequences
with all query cuts and word counts absent. Both
lexical components share the exact width, role,
left and right inventories and the pair across
their common split. Their placement laws differ
only in whether the halves keep their observed
pairing. Park further directional side tests after
E1927 and avoid an unmotivated lexical strength grid.

## Scope and models

One new producer and one auditor pass on exact
eligible E008 strict EVA TRAIN. Reconcile the
bounded UNKNOWN SHA lookup with E008, E1901,
E1165, E1922–24 and E1927. Preserve the existing
groups, separate witnesses, holdback assignments
and annotations. No raw, protected, image,
external or alternative witness data. Prior exact
scopes stay closed.

Reuse E1924's full normalized width/spelling law
trained on recorded other-fold cuts, including
opening, middle and final roles. For each width
and role count literal complete words. WHOLE
uses that empirical distribution as its lexical
component. HALVES splits each word at floor(width/2).
Within the exact two signs facing that split, and
the same width and role, independently redraw the
left and right halves from their empirical counts.
Weight each such cell by its original count.
A one-sign width uses exactly the same distribution
for both. The two components preserve exact sign
and bigram inventories in expectation, not longer
sequences that span the split. Their expected
word-form pairings can differ.

For both laws smooth the lexical component into
the same E1924 SPELL probability. Use the actual
number of training types in their width/role cell
as the prior mass, matching E1901's type-count
smoothing principle. The same mass is used for
HALVES even when it can produce unseen forms.
Widths or roles absent from fitting fall back to
SPELL. Charge all signs with the equal width
normalizer at known length and minimum three
unknown segments. Reuse exact SPELL and STATIC_TWO
as benchmarks. The query supplies no word count,
cuts or training updates.

## Support and scores

Before any query effects require 25 productive
recombination cells and 250 literal training
occurrences in them in each fit and witness.
A productive cell has positive recombined mass
on a form absent from its exact training stock.
Keep all actual training cells and all lines.
If unsupported retain fit-only diagnostics and stop.

Score complete unspaced line probabilities. Equal
group weights after bits per sign within a group.
Use 2,000 group draws and all deletions, seeds
1928000/1928100 plus comparator offsets. WHOLE
versus HALVES is primary. Positive or negative
needs the practical .01 bits per sign margin at
the mean and all deletions, with intervals on the
same side of zero in both witnesses. Report
equivalence only when all points, intervals and
deletions meet ±.01. Retain both SPELL and
STATIC_TWO contrasts. Joint forecast improvement
needs the winning lexical law over pure SPELL as
well. A robust new law can then be considered for
recurrence calibration. The score alone supplies
no word meanings or established language.

Verify exact matched margins, normalized small
probabilities, known cross-pair examples and
independent full invented scoring. Local CPU,
expected under five minutes per pass, cap 15
minutes and 512 MiB, under 4 MiB output.
Checkpoint fit support and each scoring fold.
Preserve initial failures and no retry or backfill
after actual activation.

The first complete invented producer and auditor runs
succeeded. The final qualification check still used the
previous per-witness support field instead of this study's
per-fold structure. Preserve that failure and both full
outputs. The exact model, scientific rules and source
scope are unmodified. Correct the owned completion check
and repeat only the invented qualification before
registration. No actual bytes were accessed.
