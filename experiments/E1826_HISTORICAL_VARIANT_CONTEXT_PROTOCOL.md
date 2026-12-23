# E1826 — Can neighboring words distinguish documented spelling variants?

## Decision and exact sources

Use the [six-block decision](../reports/RESEARCH_REVIEW_20261108_CURRIER_DISTANCE_AND_PHRASES.md).
E1602 and E1792 show that one-edit closeness can arise
between different expanded spellings. E1578 could not
assess q/y context transfer on Voynich. The present test
asks whether actual contexts distinguish documented same
expansions from matched lookalikes with different ones.
It tests a tool for narrowing candidate identity, without
proposing a Voynich expansion. It supplies no proof of
lexical identity when expanded strings happen to agree.

Use one pass each of the exact E013 alignment and run
archives per phase. Known-SHA histories are UNKNOWN within
coverage. Manually reconcile E013, E014, E1251, E1265,
E1602 and E1792, whose original scopes remain closed.
Verify the full paired run joins and original dispositions.
No raw edition, manuscript corpus, protected data, images,
external access or native retry. The support analysis and
scoring are one block after this preparation.

## Matched alternatives with documented truth

Use both exact immediate neighbor words within E013's
conservative runs. Focal occurrences must have both
neighbors. For eligibility a visible facsimile type must
have one expanded spelling across all accepted records,
including run edges. Record ambiguous types and exclude
them from matched focal triples. Keep every original
codepoint. Use expanded strings only as labels for the
matching and evaluation. Predict only visible facsimile
neighbors, without glyph features from the focal type.

Each matched triple has an anchor A and distinct B and C.
B has the same recorded expansion as A, C a different one.
B and C both differ from A by exactly one codepoint edit
and have the same exact visible width as each other. They
therefore share the edit class relative to A. Compare
same-expansion A/B with different-expansion A/C. Assign
whole page events to two halves by a frozen SHA256 bit.
Select one occurrence per focal form per page by fixed
record-ID hash. In each triple select equally many pages
per form in each half by fixed page hash. Let each half
use its minimum available form count, capped at 12. Both
halves require at least two pages per form. Choose triples
in descending combined balanced budget with a fixed hash
tie, and allow each expanded type in only one triple.
No neighbor contents or scores enter candidate selection.

## Held forecasts and gates

Train on either half and score the other. For each side
separately, build a full-half background count over
visible neighbor types and one unseen bucket with add-one
smoothing. Forecast each focal form's neighbor with its
balanced training counts and 25 observations of that
background prior. The shared model is the arithmetic
mean of the two separate forecasts. This uses the same
data and prior weight per form. Score both forms, both
sides and both half directions. The gain is shared minus
separate held log probability per neighbor. The primary
identity contrast is the gain for A/B minus that for A/C.
Also report the fraction of triples in which the true pair
wins, with half credit for ties.

Require 20 disjoint triples, 20 held page events and 400
held neighbors per arm. A calibration pass requires the
true-pair gain above .005 and its advantage over the decoy
above .01 bits per neighbor, in full and every triple
deletion. Both lower endpoints must exceed zero under
2,000 draws of whole triples, and at least 60% of triples
must favor the true pair with ties at half credit. Fix
seeds 1826000 and 1826001. If the gate passes, a separate
study may ask about transfer. If the study misses its
criterion or support, park this diagnostic. Page sharing
between triples and reuse of this edition limit the
resampling ranges and transfer. No independent manuscript
reading, lexical reconstruction, language or meaning.

Qualify exact pairing, ambiguity and width refusal,
disjoint page halves, normalization and invented shared
and form-specific contexts. Exercise both full invented
phases with at least 59,158 records, 123 page events and
known accepted triples. Store bounded receipts and hashes
rather than repeated detailed cell labels. Under 90 s per
phase expected, hard 180 s and 512 MiB, under 16 MiB of
uncompressed result per phase, checkpoint after inputs
and after matching. Use local CPU.
