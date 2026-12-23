# E2168. Context forecasts for documented alternatives of the exact same written contraction

## Source and original geometry

One producer and one auditor on the exact E013 paired archive
`data/processed/E013/v1/aligned_records.jsonl.gz`, SHA256
`3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d`.
Keep literal source roles, original page and line events, separate
facs and dipl fields, alignment, accepted and excluded records,
and original identity digests. Follow the history
and authored E2045, E2063, E2083 and E2152 closures. Retain the
original 59,158 accepted and 4,068 excluded records. No native
Voynich, raw, protected, image, historical edition body, new
website, or previous result payload. The bounded index miss
gives no first-use or independence result.

A center is an original accepted word. For each immediate
neighbor on its original line, use the neighbor only if its
record is wholly unchanged and its exact facsimile width is at
least two codepoints. Do not bridge an excluded record, line
or page. Keep original first/later roles for center and neighbor.
Record neighbor geometry (left/right, two roles, width) and the
two written signs at the edge facing the center. The supplied
geometry keeps availability of both sides. It includes no other
actual neighbor content and no expansion-derived properties.
When the center is held, its true expansion is only for scoring.

## Shared candidates and label forecast

Split original accepted page events by E2099 hash order into five
interleaved folds. Fit only on the other four page-event folds.
A target must be actually marked_changed with a usable neighbor,
and its exact facsimile written form must have at least two
distinct expansion labels each found on at least two separate
fitting page events. Build the candidate set solely from those
fitting labels. All omitted and novel labels go to explicit OTHER.
Keep targets with true labels outside the candidate set.

The three arms share candidate priors. On all fitting marked
cases of this exact written form, aggregate by supported label
or OTHER. Add .5 for each candidate and OTHER. At its exact
neighbor geometry use the geometry-specific counts with ten
prior-equivalent cases from that written-form prior. BASE
uses that complete normalized probability over expansion labels.

For context probability first use a fitting lexicon of sign pairs
and one OTHER pair per side. A pair unseen on that side enters
OTHER. The side base uses all observed fitting pairs plus .5 per
candidate pair and OTHER. Refine by the exact neighbor geometry
using 20 prior-equivalent contexts from the side base. Both
context arms use the same geometry law and 20 such contexts
for shrinkage. Each candidate expands to a known literal label.

SAME_CONTEXT learns pair frequencies at the same written form
and exact expansion label in the fitting folds. TRANSFER_CONTEXT
learns the same expansion label's frequencies excluding every
occurrence of the held written form, using all other eligible
documented forms, including unchanged ones. Use original accepted
centers in the pair law with their known labels in fitting only.
Assign no context likelihood adjustment to OTHER. For each model
multiply the candidate prior by its likelihood ratios relative
to the matching geometry law on each available side and normalize
over the original finite candidate set plus OTHER. With no
relevant counts, the likelihood ratio is exactly one. No neighbor
score acquires facts from held truth. There is no flexibility
to enroll a new expansion during native assessment.

## Outcomes

Use paired equal-page-event group log differences in bits for
SAME_CONTEXT−BASE, TRANSFER_CONTEXT−BASE and TRANSFER_CONTEXT−
SAME_CONTEXT. The main roster requires 100 selected marked words
in 18 page events and six distinct written forms. Require 20
known nonmodal target expansions in eight pages as a separate
main ambiguity support gate. The nonmodal companion retains only
known candidates other than the BASE modal label, with 30/12
and four forms, and will be interpreted as a conditional subset.
Retain top-one counts and OTHER exposure, including unscored
ineligible cases. Require positive gain by .02 bit under a paired
2,000-resample range and every page deletion. Report transfer
gain, same-form-only gain, equivalence/open and unassessable
separately. If transfer independently loses to the same-form
arm, record the loss and avoid a claim of equally good transfer.
This establishes a capability on one edition with known labels,
without semantic testing or any identified Voynich reading.

Use seeds 2168000 plus 100 for the nonmodal panel and 0,1,2
in listed contrast order. Local CPU 240 seconds and 768 MiB per
phase, 4 MiB encoded output and 1 MiB progress. Checkpoint source
intake, fits and held page events. Qualify finite true and wrong
context examples, full independent invented producer and auditor,
result reconstruction and 84 regressions. No native rerun or
backfill, and exact phase scopes close or retire on failure.
