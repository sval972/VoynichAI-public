_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2069 — The one-edit order cost before and after width-preserving expansion

## Frozen paired evidence

Johansson, Menota v0.9.9, CC BY-SA 4.0. Reconstruct annotated
span and unchanged parts independently for every accepted marked
change. Retain the full accepted and excluded census and original
page, line and record identity. Assign recorded line-event ranks
within a page by first archived appearance, including eligible
excluded records with complete event identifiers. Score the
accepted occurrences, sorted by original line-event rank then
archived byte offset. Keep the same order for all versions.
Count pages where this grouping changes the accepted byte sequence.
This is an editorial recorded order.

Each accepted word supplies exact written and expanded codepoint
strings. No additional Unicode normalization, transcription
conversion or language rule enters. Construct the following three
entire parallel layers on the same original positions.

- WRITTEN uses the exact recorded facsimile reading.
- SAME_WIDTH uses the documented expanded form when the exact
  codepoint count equals the written count. It uses the written
  form for all remaining occurrences. Verify the original width
  at every accepted slot in this controlled layer.
- EXPANDED uses all exact documented expanded forms.

The controlled layer changes spelling at documented positions.
Its vocabulary and edit graph can differ even though its widths,
word count and positions match the written layer. It is a
calculation from observed paired records rather than a new edition.

## Graph and outcome

On each page separately, build the exact ordinary one-edit graph
over the distinct complete strings within a layer. Allow equality
for reuse, ordinary substitution, insertion or deletion between
distinct types, and unlimited reuse. Use E2067's exact fresh-start
counts with empty outside stock for arbitrary word order, fixed
first-attestation lines, and fixed token order. Use the same root
criteria per layer even if an exact spelling is repeated in
different positions. Do not use unrecorded word strings or allow a
hidden intermediate. Keep type counts, edge counts and hash-bound
first positions, edge geometry and roots. Report all three minima.

Order cost is the difference between the fixed-token and free-page
minimum. Normalize every paired difference by the same original
accepted word count of the page. Weight pages equally. Primary
SAME_WIDTH minus WRITTEN asks whether changing documented spellings
can move the quantity even when every original position has the
same width. Also compare EXPANDED against WRITTEN and SAME_WIDTH.
The latter contrast therefore adds only the remaining actual
width-changing annotations to a known controlled layer. Effects
need not add on a component or lexical interpretation.

Require at least 40 original pages, 30 intervention pages, and
200 actually changed slots for the relevant pair. Include pages
without a change in the mean if eligible overall. Use the frozen
2,000 page-resampling range, all single-page deletions, outward
numerical packing and practical proportion margin .01. A signed
result applies to the tested original positions and representation.
An outcome supplies no historical alphabet, intended word meaning,
or inference about a native Voynich spelling.

## Audit and resources

Keep a compact per-page identity and graph certificate instead
of all individual raw words. Reverse first-position reconstruction,
direct edge enumeration, and graph search implement the audit.
Owned checks include a known width-preserving cost change and a
dense 512-type page through all three stages. Retain progress and
uncertainty from the original archive. One producer and auditor
pass on the exact E013 alignment. Limit 220 seconds and 768 MiB
per phase, four MiB encoded result, one MiB progress. Stop at
any guard and keep the original partial with unused passes retired.
No retry, variant gate, raw edition, Voynich input, network,
image or protected access.
