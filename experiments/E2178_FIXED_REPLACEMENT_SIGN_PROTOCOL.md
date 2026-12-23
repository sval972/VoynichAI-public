# E2178. Predict the replacement sign at a fixed word-change site

## Question and source

E2177 distinguishes some ways of choosing a changed position.
The present study gives every rival the actual position and
the same exact allowed replacements. It asks whether preserving
the rest of the word predicts the new sign beyond knowing the
role, typed length and position, and compares typed order with
a law that can group signs into variable-length units.

Read the exact strict E008 derived TRAIN archive once per phase,
results/E008/v1/converted_loci.jsonl.gz at SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
[Source history and candidate decision](20261118_E2178_CANDIDATE_DECISION.md).
Reproduce E2177's original grammar-independent roles, page and
group identities, exact original line and word order, source-
specific shape and interrupted return rosters. Original E1711
roles are required. Keep the two separate original witnesses
and both sets of exact, distinct and other window counts.
No other uncertainty policy, prior exact payload, protected,
external, raw or historical material.

## Normalized replacement forecasts

Condition on three original successive slots in one page and
role with equal end shapes (width, initial q and final y) and a
differently shaped intervening word. A scored event has exactly
one changed typed sign. Give the observed changed position to
all arms and keep every other sign unchanged. The candidate
list contains every different sign preserving the same shape.
It includes fitting-known and unfamiliar complete words. All
models normalize precisely on that list, including when a
literal marker forces candidates to be restricted.

Use the same three off-fold strict TRAIN folds per original held
fold as E2177, with the next fold reserved. POSITION counts the
original signs by exact role, typed width and absolute position
in the fitting corpus, adds one-half per eligible sign, and
normalizes. It has no evidence from the other signs. TYPED
uses E2090's TYPED2 word scores and GROUPED its GROUP2
scores. Both have their documented common word width and
familiarity budgets before conditioning. Their typed and
grouped orders supply different complete spelling probabilities.
No changed-site, event-rate or replacement parameter is fitted
on eligible held outcomes. Score each full candidate word
with the known site and other signs. The log contrast therefore
compares conditional forecasts for the sign alone.

## Fixed support and decisions

ACTIVE includes at least two legal replacement signs and a
greater than 1e-8 difference at any predicted candidate across
the three distributions. This selection depends on the supplied
anchor, site and fit, without using the actual replacement.
FULL contains all recorded eligible variants. WITHIN_LINE and
UNFAMILIAR restrict active targets to their original line or an
outcome absent from the fitting vocabulary. Require 40/14,
45/15, 25/10 and 18/8 scored cases/physical groups respectively.
If either ACTIVE view lacks support, keep all outputs and report
the failed primary support. No companion can rescue it.

Equal physical group weights, 2,000 fixed group resamples,
all group deletions and .02 bit practical margin. Compare
both context laws against POSITION and GROUPED against
TYPED. Declare a joint winner only if it beats both rivals in
both original witnesses. Preserve both context improvements
with unresolved separation, practical equivalence or open and
mixed outcomes. Differences here apply to the supplied legal
sign and geometry. They make no claim about an original
physical writing operation or meaning.

Compare the two independent legal-site constructions, role and
position counts, log normalization, both full owned native-style
paths and all 84 scientific regressions. Both native phases are
local CPU, 240 seconds cooperative and 768 MiB, 8 MiB
uncompressed per result and 32 MiB across the package. Expect
under two minutes of analysis. Checkpoint by physical group,
preserve original failures and retire the unused exact pass on
failure. Scope is limited to the declared conditional question.

Retain the integer position counts and both model log-weight
arrays. A separate output verifier reconstructs probabilities
without duplicating their arrays in the source artifact. Use
`python -B -m results.E2178.preparation.verify_outputs` or add
`--owned RUN_ID` for an existing rehearsal.
