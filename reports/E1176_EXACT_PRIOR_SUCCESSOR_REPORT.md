# E1176 exact-prior exception — Static whole-word successors lose to every control

1 November2026, cycle20block1. COMPLETE/CRITERION_NOT_MET; independent audit PASS.

## Plain-language account

**Question.** Does remembering the preceding whole written word improve forecasts
of the next complete spelling beyond word frequency, initial-letter calibration
and the existing local spelling baseline?

**Approach.** Learn fixed predecessor-successor counts on other physical leaves.
Use unchanged spelling profiles and compare complete-word probabilities, including
first words, unfamiliar words and every negative leaf. One control receives
exactly the same probabilities for all25initial letters and the same style
posterior as the successor model, so better initial guessing cannot alone win.
A separate wrapper reads exact fraction priors; it changes no model or criterion.

**Finding.** The successor model loses to all three controls in both transcriptions.
Against frequency alone, losses are about0.161/0.311bits per original word;
against exact initial matching,0.194/0.372; against frozen spelling,2.126/2.245.
Every registered fixed-fit group-resampling range is wholly negative. None of
six primary requirements passes. The independent reconstruction agrees.

**Why it matters.** The tested static successor-count hierarchy does not earn a
place in the stronger predictive baseline. More detailed word contexts are not
automatically useful, and initial matching does not reveal a hidden body gain.
This is a bounded adverse result for an explicit implementable mechanism, not
a discovery that the manuscript lacks syntax, meaningful words or word relations.

**Limitations.** The hierarchy's fixed empirical smoothing can assign poor
probability to unfamiliar forms; its loss cannot distinguish absence of lexical
information from sparse estimation or a mismatched law. Word counts K are given;
complete spellings and lengths are predicted, but complete writing generation
is not evaluated. Adaptive TRAIN and related transcriptions are not independent
confirmation. Typed words/letters are uncertain physical units. No language,
reading, historical cause or intermediate breakthrough is established.

**Next step.** Close this static-count/strength/control/target grid. No tuning
of concentration, predecessor classes, word subsets or latent states follows.
Select a materially different mechanism or changed evidence, with bounded prior
review; do not spend protected evidence transporting this failed comparison.

## Complete primary results

Gain is LEXICAL minus comparator, bits/originalword, equally averaged over all
original physical groups. Positive would favor LEXICAL. Ranges are2000paired
whole-group fixed-fit TRAIN resamples (seeds1176000/1), not refitted confidence
intervals or independent-source uncertainty. Firstwords remain in denominators.

|Witness|Comparator|Mean gain|2.5%–97.5% range|Negative groups|
|---|---|---:|---|---:|
|ZL_EVA|FIRST_MATCHED|-0.194464|[-0.233104, -0.154101]|39/43|
|ZL_EVA|FREQUENCY|-0.160518|[-0.196410, -0.123845]|39/43|
|ZL_EVA|FULL|-2.126383|[-2.358143, -1.916885]|43/43|
|IT_EVA|FIRST_MATCHED|-0.371759|[-0.415274, -0.326649]|45/45|
|IT_EVA|FREQUENCY|-0.310836|[-0.349291, -0.270155]|44/45|
|IT_EVA|FULL|-2.244621|[-2.425372, -2.061449]|45/45|

AllLEX>FREQUENCY.01/FIRST_MATCHED.005/FULL.01 requirements AND lower>0 fail.
Pooled values and every original word/leaf record remain in output; none rescues
these six primary failures. FULL was added prospectively before native effects,
not after seeing the empirical model lose. FIRST_MATCHED matches the entire
25letter vector after mixture and uses LEXICAL's own posterior. This is a
pointwise conditional control, not a claim of equal unconditional generated MI.

## Verification, source scope and original failure

Original E1176v2 failure/partial/closure remain unchanged under results/E1176_v2.
Its3consumed+3retired passes were not resurrected. Actual human grant question
call_4bd5b7a77ab74b9887caebfabcb6e677:0 explicitly authorized a separate six-pass
schema-only exception. Proposal4a6f9ad0a9 and actual-grant6bb84dddde commits
preceded new native access. The constructor reads unsigned exact fractions;
producer uses Fraction and auditor independently divides integer components.
Thirteen scientific checks/full-sized rational-prior qualification reproduced
EVERYsaved decimal-prior fit/word/filter/vector/group/bootstrap/outcome unchanged.
Both original mathematical cores and all six scientific criteria stayed frozen.

The new producer and auditor each read/hash/decode the same three named derived
TRAINfiles once: E1151parameter bundle and separate E1165EVAframes. No nested
old verifier/binding traversal, original corpus/teacher, images, protected text,
STA, external source or model refit. All2257lines/19933words/88groups retained.
All10fittingtables pass>=1000pairs/>=100predecessor-role rows. Seen predecessor
support3494positions/43groups ZL and9758/45 IT passes before scores. Tables are
static, query leaves excluded from fitting; only class filters update causally.

The independent auditor reconstructs every table/word probability/25initial
vector/filter/latent-joint telescope/leaf score/bootstrap/decision within the
frozen tolerances. Producer44.895seconds, auditor25.702;1,983,865decoded source
bytes per phase. No censor/failure/partial repair or timing retry. All six new
passes consumed/closed, remaining0. Source reuse/history UNKNOWNindex plus
manual known exposures remain explicit; no pristine-data claim.

Protocol experiments/PROPOSED_E1176_EXACT_PRIOR_EXCEPTION.md (unchanged science
from E1176_LEXICAL_SUCCESSOR_V2_PROTOCOL.md); proposal freeze
 data/metadata/C19_E1176_exception_proposal_freeze.json. Complete records under
 results/C19_E1176_exact_prior/v1; audit/production freeze/closure alongside.
Exposure ledger data/metadata/C19_E1176_exact_prior_exposure.json. Current
allowance weekly12%used=88%remaining, secondaryunavailable; research continues.
