# E1431 — Do contextual gallows preferences transfer between forms?

Cycle 72 block 1. Bounded decision packet:

1. Select a four-way prediction of the gallows identity inside
   a supplied standalone or c…h form. A shared component law
   predicts that contextual preferences can transfer between
   forms after controlling their different identity frequencies.
   A form-specific law can favor contexts learned in the same form.
2. Park the exact q-count side and validation variants.
3. Park physical acquisition until a separate evidence role and
   independently constrained object are available.

E1405 tested how often a gallows appears inside a group given
literal letter counts. E1391 tested one-to-one renaming across
Currier cohorts. E1192 tested local address separability. The
present endpoint is which gallows appears, given its form.
The comparison tests a transcription-level prediction only.

Use the exact E1165 TRAIN frames. Parse each word using the fixed
E1182 units. If any word fails, keep the line as excluded with
failed word indices. On eligible lines score f, k, p, t alone
and cfh, ckh, cph, cth by their middle glyph. The local context
is the immediate grouped unit on either side within that word,
with distinct boundary sentinels and all neighboring gallows
collapsed to G. Give the line role of the word, first, last,
or interior. No current identity enters the context.

Use the five original group-excluded folds. In each role,
match the number of donor events between forms using a
fixed SHA256 ranking of view, line index, word index and
unit index. Rank without using glyph identity. All targets are
scored. For each role and form, the fitting marginal on the
four identities uses half counts, estimated on all off-fold
events of that form. For the matched donor subset, smooth the
contextual identity distribution with eight pseudo-events
from its matched donor marginal, also half-count smoothed.
Divide that distribution by its donor marginal elementwise.
Multiply the ratios by the target-form marginal and normalize.
OWN uses the target form's context ratios. CROSS uses the
opposite form's ratios. MARGINAL ignores context. Equal donor
counts control exposure, while the target marginal is shared
by all three forecasts.

Require 100 targets in 15 groups per form and witness, and
50 targets in ten groups where both matched donors have at
least three events at that context. Gate jointly before scores.
Equal-group bits per target, 2,000 resamples, seeds 1431000
through 1431003 in view then form order, E1416 zero rule.
TRANSFER_GAIN requires CROSS minus MARGINAL >.01 with positive
lower endpoints in both directions and both witnesses.
FORM_SPECIFIC requires OWN to beat CROSS and MARGINAL by that
margin in every direction and witness. Otherwise unresolved.
Retain all results, including sparse contexts and unknown words.

Four exact derived TRAIN passes. E1404 history and E1165/E1182
records establish reuse. Use direct and regex segmentation,
sorted versus bounded heap sampling, and float versus rational
probabilities. Verify role, context masking, sample equality
and normalization on owned examples. 90 seconds and 4 MiB per
archive. No raw, protected, image, annotation, external access
or earlier verifier. Preserve failures and retire unused passes.
