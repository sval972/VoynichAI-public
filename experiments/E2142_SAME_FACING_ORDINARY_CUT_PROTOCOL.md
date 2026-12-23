# E2142. Predict ordinary cuts at the same facing signs

## Scientific decision

E2119 and E2121 measure strong edge signals on a
supplied-width assignment. E2140 and E2141 leave the primary
uncertainty-policy projection open. Here every alternative
has the exact directed pair used by those first-order local
scores. If complete word spelling carries usable information
beyond width and whether each possibility was seen in training,
the documentary law should beat a reference with those same
width and category probabilities. If length and category
weights suffice on these cases, extra spelling detail should
be equivalent or worse while the width/category reference
beats equal odds. The same tape and role indices hold in both
predictions. Either can remain unresolved.

## Input and boundary

One producer and one auditor pass on
`results/E008/v1/converted_loci.jsonl.gz`, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Use the exact E2141 original strict derived TRAIN projection
for ZL_EVA and IT_EVA separately, including the original
line and join eligibility, sign/span interpretation and
five physical-group folds. The expected complete populations
are 682 and 1,575 lines, 5,000 and 12,676 noninitial tokens,
and 4,318 and 11,101 adjacent noninitial pairs. No source
search, raw source, images or protected files. The historical
passes of E2129, E2139, E2140 and E2141 remain closed.

Literal E008 history lookup is recorded in
the E2142 lookup.
Its index miss grants no authority or independence. Manual
reconciliation with the completed E2119/E2121 width assignment,
E2124/E2129 uncertainty roster, and E2139–E2141 explicitly
identifies the repeated derived source and manuscript transcriptions.
The same archive is mechanically walked by the established
strict parser. No protected row contributes to either model
or measure. No additional raw or protected source is opened.

## Frozen target and models

Use each true consecutive pair from the noninitial tail once
as a target, even if it overlaps another target. Both actual
word widths must be at least two. Give the whole two-word
tape, its two original roles, one space, the exact ordered
signs immediately around the true space, and the rest of the
line's existing spaces. Give every cut offset equaling that
facing pair with both widths at least two. Keep only sets with
at least two cuts. The true offset, individual widths, their
order and word class memberships are withheld as answers.
Candidates determine their own widths and training membership.
All candidate halves have the same outer endpoints and each
of the two original roles remains fixed. The true pair is
included at its original offset. Save the roster census,
partial exclusions, candidate counts and hashed context.
Do not expose candidate spellings in the report.

Use the same full-spelling probabilities as E2139 with cap
48. DOC uses the documented fragment list. FREQ and AWARE
use capacity-by-width matched alternatives. TYPED2 is the
typed second-order law. Their word probabilities share the
width and conditional familiar/unfamiliar budgets. Score
a cut by the product of the two original-role probabilities.
WIDTH_FAMILIARITY uses those same role/width/category
budgets. Divide the corresponding category mass uniformly
over every typed word supported in the category, including
all possible strings absent from the fitted stock. Membership
is evaluated separately on every candidate. FAIR gives
every legal cut equal probability. CONTINUOUS is the E1124
continuous typed sign-plus-space model from E2141. Fit
complete strict noninitial line tails separately by view.
Evaluate the full tail with only the target cut moved. No
fake starts or ends are added for interior pairs. The fixed
capacity and word-law source are shared. Differences between
models are still joint probability differences.

Every fit uses only the other physical folds of the same
view, regardless of held target enrollment. Normalize each
law on all eligible cuts and score log2 probability assigned
to the exact recorded cut. Record per-target supporting
metadata, diagnostics, and physical-group scores. Producer
enumerates cuts by neighboring-sign pairs and normalizes by
logsumexp. Auditor reconstructs the pair by independent cut
prefixes and suffixes, reconstructs each full line by word
replacement and uses an independent scalar normalizer.

## Declared outcomes and limits

Both FULL panels must pass 100 choices and 15 physical
groups before any fitting or scoring. Record separate census
counts even if one view fails. If either fails, retain both
censuses and issue UNASSESSABLE_SAME_FACING_SUPPORT.
ALL_UNFAMILIAR requires 60 choices and 12 groups and retains
a target only when every proposed half in every alternative
is absent from off-fold stock. It is secondary and cannot
rescue FULL. Do not shrink the thresholds or change the
candidate roster to improve participation.

Use the existing 2,000 paired group draws, equal physical
group weighting and every single-group deletion. Preserve
the existing .02 bit margin and status definitions. Seed
2142000 plus 1000 per view, 100 per panel and the listed
contrast index. DOC over WIDTH_FAMILIARITY and over FAIR must
both pass POSITIVE in both primary views for the documentary
increment. If DOC over WIDTH_FAMILIARITY is equivalent or
negative and WIDTH_FAMILIARITY over FAIR is positive in
both primary views, prefer the simpler explanation for this
comparison. All other primary verdicts are OPEN_OR_MIXED.

Registered diagnostics in order are DOC over WIDTH_FAMILIARITY,
DOC over FAIR, WIDTH_FAMILIARITY over FAIR, CONTINUOUS over
DOC and over FAIR, DOC over TYPED2, TYPED2 over
WIDTH_FAMILIARITY, DOC over FREQ and DOC over AWARE.
These cannot change the primary outcome. The conditioned
roster is deliberately selective and potentially rare. No
cross-view pooling, automatic protected confirmation,
historical interpretation, or certified intermediate
breakthrough. Dependence within a group is retained. Fixed
held score intervals omit refitting and selection uncertainty.

Use local CPU with 240 seconds and 768 MiB per phase,
serialized result under 8 MiB and checkpoint under 1 MiB.
Preserve first failures. No retry or backfill after a native
source pass starts. Both native passes close after completion.
