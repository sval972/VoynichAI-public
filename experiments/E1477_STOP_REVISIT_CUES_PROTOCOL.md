# E1477 — Does earlier sign recurrence help predict word stopping?

Cycle 80 block 5. A local stopping law uses age, line role
and the latest two signs. A revisit-sensitive law also uses
whether the recent sign appeared earlier in the same word.
The preceding sign's own recurrence is a matched rival.
E1413 predicts final glyph identity from prior addresses.
Here the target is the actual stop decision. E1476 motivates
exact matching of fitting stop margins across comparisons.

Use the exact separate E1165 literal TRAIN frames. Predict
stop or continue after each sign from the third onward.
Use age capped at eight, line role, and the last two signs
as the detailed cell. For both cues search only the earlier
prefix before those two signs. CURRENT asks if it contains
the latest sign, and PRECEDING asks if it contains the sign
before it. No final length or future sign is supplied.

Fit on the other physical folds. Use Jeffreys pooled stop
rate, then shrink age/role to it and age/role/recent-sign
to that, each with sixteen pseudo-visits. For a detailed
cell of n visits let q be that parent stop rate. BASE adds
sixteen visits at q to the detailed cell. Each cue divides
the same sixteen visits between its two flag rows in
proportion to their observed exposures. The exposure-
weighted mean of either cue's forecast is exactly BASE.
Fit all eligible events. Score only targets whose detailed
cell has at least five fitting visits for each flag value
of both cues. Retain all counts, unsupported cases, fold
ownership and ordered event digests.

Require 500 supported targets, 20 groups, at least 100
stops and 100 continuations, and 100 cue-disagreement
targets in 12 groups per witness. Otherwise report
UNASSESSABLE_SUPPORT. Equal-group bits per scored decision,
2,000 paired group draws, seeds 1477000/1477001. A win
means both means >.005 and both lower ranges >0. CURRENT
or PRECEDING wins only over both alternatives. BASE wins
by the same rule. BOTH_USEFUL records two gains over BASE
without directional separation. SMALL_GAPS requires all
three paired ranges within ±.005. Otherwise UNRESOLVED.
Report the fitted repeat-minus-first-visit shifts as a
descriptive diagnostic on the same scored contexts.

Four derived TRAIN frame passes. No raw, protected, image,
external or earlier result access. Alternate recurrence
traversal, subtractive fits, rational margin identity and
independent group draws. Owned checks cover same past,
no lookahead, margin preservation and output envelope.
90 seconds and 4 MiB per phase. Preserve failures and
retire unused passes.
