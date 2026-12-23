_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1109 — Conditional q-prefix placement versus word-composition explanation

Registered 26 October 2026 after the first revised-roadmap six-block review.
This is the next empirical question, not a parameter rescue for E1107/E1108.
H002/H004 conditional string mechanisms; no phonetic, semantic or historical
prefix identity is presumed.

## Prior work and changed scientific decision

E105–108/E128 establish a q/y boundary relation. E713 preserves fine junction
information under whole-word inventory references. E022/23 measure edit/equality
while keeping endpoints fixed; E340/346 test specific full-word copying.
E031/36/37 already supply qualified matched-base conditional mathematics for
r/m **terminal position**, and are reused without reopening that branch. E262/263
test f/p spelling channels, not q-prefix placement. E1107 whole-word prediction
fails its gain criterion; E1108 line continuation is inconclusive. None of these
completed local tests reports the following exact q-stripped-base comparison.
Repository prior review does not establish scholarly novelty.

Question: among identical remaining spellings on the same page and in the same
line-position role, is leading q placement still associated with preceding y?
**WORD_ONLY:** q is assigned exchangeably within those exact strata; word/page/
role composition explains the aggregate boundary association. **NEIGHBOR_OR2:**
the conditional odds of a leading q are doubled after y, with the same stratum
totals. Both mechanisms receive the same stripped skeleton, position and q totals.
This is a conditional mechanism test, not a complete writing system or decoder.

## Inputs and self-consistent reassignment

Use unchanged E030 strict TRAIN native ZL/IT EVA/STA. Same E713/E1107 source
identities, original memberships/split, no raw/full corpus, new source, image or
holdout. Metadata first; retain source row/locus/token index/group/page.
Targets are every non-initial token in each eligible original line. EVA q/y,
STA D1/A2 remain fixed. Remove exactly one first q unit when present; otherwise
retain the complete word as its base. Preserve empty-base cases as excluded
(a lone q cannot be reassigned without creating an empty word); no further
prefix/suffix deletion, selected vocabulary or normalization.

For target token index i, b=last(previous)==y; Q=first(target)==q.
Stratum=(page, exact remaining unit tuple, role), role SECOND if i=1,
otherwise LAST if i=n-1, otherwise INTERIOR. SECOND takes precedence. Do not
condition on original target length: it differs by the hypothesized q itself.
Every nonempty base preserves its last unit when q is inserted/removed.
Thus b flags, all word endings and line skeleton/roles remain unchanged under
complete simultaneous q-label reassignment; unlike arbitrary partner shuffles,
the reference is a consistent string decoration law on supplied bases.
Keep deterministic/rare/one-sided strata and every exclusion in the denominator.

## Frozen exact comparison

In each stratum let N=occurrences, Y=preceding-y count, K=q count, A=observed
y/q count. Under WORD_ONLY the exact count weight at a is
C(Y,a)C(N-Y,K-a), normalized by C(N,K). Reuse E037's qualified integer
fixed-margin convolution with explicit q/y field mapping. Independently audit
using the qualified consecutive hypergeometric recurrence and direct small
enumeration. Combine strata independently under these explicit mechanisms.

NEIGHBOR_OR2 multiplies each weight by2^a and renormalizes in each stratum.
Exact conditional likelihood ratio OR2/WORD_ONLY is the product over strata of
2^A C(N,K) / sum_a(C(Y,a)C(N-Y,K-a)2^a).
This charges normalization and fits no stratum intercept or effect parameter
from the outcome. Report log2 likelihood ratio, total observed/expected/excess,
exact upper/lower tails, full distribution, all stratum/group contributions,
support concentration and raw aggregate2x2 for comparison. Empty strata absent;
occupied deterministic strata remain and contribute likelihood ratio1.

Readiness in **all four views**: >=50occurrences in variable strata,
range has >1possible value, not merely a changed word. If failed, preserve all
support tables and label comparison UNASSESSABLE without relaxed scopes.

Primary positive criterion: exact OR2 likelihood ratio>1 and WORD_ONLY upper
tail Holm-adjusted<=.05 in all4views. Holm across all4predeclared upper tails,
even when related views yield identical tables. These are finite conditional
reference probabilities, **not** calibrated discovery p-values after adaptive
TRAIN reuse or probabilities that a historical mechanism is true. Report raw
values and do not multiply witnesses as independent evidence.
If all OR2 ratios<=1, label fixed OR2 NOT_SUPPORTED, not proof of independence;
otherwise an unmet positive conjunction is INCONCLUSIVE. No effect-size fit,
odds grid, base edits, broader spacing, folio pool, threshold or added data rescue.

Positive result constrains a composition-only q-decoration account and motivates
a future prospective test; it cannot distinguish meaningful grammar from a
nonsemantic neighbor rule. Negative/unassessable outcome parks this fixed law.
Novelty and independent confirmation remain separate gates to a breakthrough.

## Checks and finite resources

Qualify before native scoring: all small2x2 margins versus exhaustive assignments,
exact normalization/convolution/mean/tails, OR2 normalization and likelihood,
deterministic/empty/rare/extreme cases, skeleton-ending invariance, original
line barriers, composition-only and neighbor-dependent positive/negative controls.
Reuse E037 math and its tests; no new generic apparatus stack.
Independent audit reconstructs every base/stratum from original archived TRAIN,
checks source membership, all counts and full exact mass/likelihood by a different
recurrence, all decisions and group contributions. No production imports.
Freeze protocol/inputs before code; code/tests before scoring. Fresh outputs,
preserved partials, compact gzip ledgers; expected<2minutes perphase, hard600s
and32MiB. BasePython313-B-Xutf8/no bytecode/projectTEMP; no installation/cloud/
source/holdout/contact/reset. Plain-language report, records and local commit.
