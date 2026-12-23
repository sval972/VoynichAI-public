# E1145 — Word wrapping creates onset length selection but misses calibration

31 October 2026 cycle10block1. WORD_WRAP_POSITIONAL_CRITERION_NOT_MET; independent replay audit PASS.

## Plain-language explanation

**Question.** Could longer first words arise because they did not fit at the
end of the preceding line, without special first-word spelling rules?

**Approach.** Freeze one productive word distribution learned from other groups.
Both rivals draw independent words from that same distribution at every position.
One cuts lines after independently generated word amounts. The other wraps a
whole word onto the next line if adding it would exceed a fixed length budget.
The budget is the rounded-up average typed line length in fitting data only.
No actual query lengths, words, first words or word counts are given.

**Finding.** Wrapping creates a positive first-minus-interior length excess
without a special first-word state. Its medians are about .787/.809typed units,
versus observed .508/.469. The count-cut reference stays near zero and is UNDER
in both views. However, the wrap model misses the frozen quantitative rule:
ZL lies inside its cohort envelope but its median gap exceeds .10, and IT is
OVER with the observation below the envelope. The overall criterion fails.

**Why it matters.** This finite model demonstrates a specific nonsemantic way
to produce the direction of the known effect, but does not quantitatively
explain it. Positional length information alone cannot identify special first-
word spelling or linguistic function. The tested width/word law is now closed;
no width search, new initial law or selective view rescue follows.

**Limitations.** Nominal EVA typed length is not ink width; source boundaries
and words are transcription units. Adaptive TRAIN, related views and known
positional prior art. This is a generated positional check, not a likelihood
comparison: proposal trace density is not the marginal density of wrapped text.
Other manuscript constraints, including recurrence, were not tested here. No
physical writing practice, language, reading or certified breakthrough follows.

**Next step.** A bounded physical feasibility question can distinguish ordinary
common-width greedy wrapping from other line formation: could the next visible
line's first whole word fit into the preceding line's remaining space? Use a
conservative right-margin lower bound from the same uniform paragraph and
uncertainty intervals for word width, endpoints and spacing. This is a new
observational mechanism test, not retuning this generator or reopening E1130's
wholeword-identity panel. First register a finite eligible TRAIN source/history/
selection/reading package; no pixels or new source access was performed here.

## All frozen positional outcomes

| View | Generator | Observed D | Median | 39-cohort 2.5–97.5% envelope | Flag |
| --- | --- | ---: | ---: | --- | --- |
| ZL_EVA | AMOUNT_CUT | 0.507587 | -0.038706 | [-0.378951, 0.256869] | UNDER |
| ZL_EVA | WORD_WRAP | 0.507587 | 0.786747 | [0.416046, 1.036844] | NOT_FLAGGED_BY_THIS_CHECK |
| IT_EVA | AMOUNT_CUT | 0.468954 | 0.027358 | [-0.234924, 0.238779] | UNDER |
| IT_EVA | WORD_WRAP | 0.468954 | 0.809073 | [0.653117, 1.046835] | OVER |

D=first word length minus mean of WITHIN-LINE interior lengths, excluding last,
equal-line within-group then equal all43/45physical groups. All682/1575original
eligible retained-line opportunities preserved, including singleton groups.
Point margin .10 and original39cohort linear percentiles. Positive required
WRAP inside envelope ANDwithin .10median gap in BOTH views, count-cutUNDER both
and wrap-minus-count median>.10both. Only the latter directional contrast and
count reference condition hold; partial success cannot rescue the conjunction.
No new C score, endpoint, subset, class, width or threshold was selected.

## Exact models and selection accounting

Q(word)=unchanged E1124 GLOBAL CONT law normalized for word count1, generated
by the previously qualified conditional sampler. All positions use SAMEQ, no
dictionary, profile, FIRST/BODY state, cache, special first or new spelling fit.
Count-cut uses immutable E1128mu/E1129shared Gamma-PoissonK>=3 and IIDQwords;
this differs from the earlier whole-line CONT generator and is named explicitly.
WORD_WRAP places the first word even if oversized, then appends next word iff
current length+1+new word length<=W. Otherwise emit and carry the SAME unmodified
word; exact fits accepted, no trimming or changed terminal spelling. Fresh
group start, no burn-in, count/word streams separate. Paired models share the
same independent word-proposal seed per group, not actual manuscript inventory.

After native generation, an additional authored-record search found the earlier
LR106/E737–E740 corridor-study review: the external description advertises
packing/remaining-space models, and inspected methods use supplied pixel widths
and transcription units. This is relevant prior art, not a new source read or
an input to this frozen generator. No novelty claim is made. E741's distinct
drawing-interruption paired-support test failed and stays CLOSED; the proposed
ordinary paragraph feasibility question cannot lower or rescue that gate.

Widths by original fold: ZL[50, 52, 53, 52, 50], IT[54, 55, 55, 55, 53], computed as
ceil fitting mean typed line length including spaces. No query width or D used.
Original selected-line criterion is >=3words: the first n eligible wrapped lines
are retained, with EVERYshort line and terminal lookahead recorded, up to
10*n+10emissions. In these complete cohorts there were ZEROshort lines and
ZEROoversized word proposals. That is the actual result, not a rule forbidding
them. The model remains an explicitly selected-line cohort with original counts
of retained opportunities, not a complete physical page-layout law.

Twelve scientific checks passed: seven inherited word/count/sampler checks and
five necessary new controls for exactfit/carry/oversized/short/cap behavior,
finite exact two-state wrap length selection, IIDzero expectation, shared prefix/
seeds, fit-width isolation/source guards and opposed primary criteria. The
finite stationary control is a method check; native groups use their frozen
fresh starting state, not an undocumented stationary initialization.

Audit replayed1,537,494word proposals/176,046retained
model lines across390checkpoints, 3432group shared-prefix
checks/628,902identical prefix words and
6864group endpoint records. Independent original-row
Neumann sampling, direct word probabilities, separately implemented greedy
cuts/index ranges, all Gamma/Poisson/RNGstates, source identities, original
opportunities, ALLshort/kept/pending coverage, rational D and39cohort quantiles/
criteria were checked. Maximum direct word residual2.84e-14
nats, trace residual1.42e-14, Neumann at most
85iterations. Same source definitions/math/NumPy/PRNG
limit independence; this is no independent historical or paleographic reading.

Source-free forecasts380.047sproducer/432.346sauditor passed750s. Actual
production143.356s(launcher147.65s), audit142.565s,
31,066,253outputbytes before final metadata. Hard900s/phase128MiB
unchanged; all failed-case rules held, no native failure/censor/drop/redraw/
restart/threshold/width/word-law/eligibility/model/source/seed repair.

Only E1122derivedTRAINoriginals,E1124GLOBALsnapshots,E1128countmetadata,
pinnedE1141observed aggregates and qualified code. No E1142profile fits,
metadata/projection/teacher frames, raw/private/processed corpus, protected
VAL/FINAL/providerTEST/STA, images, retrieval, E1135VALfeatures or old generated
cohort bodies. Original source/exposure/checksum/partial/closure records stand.
Local CPU/TEMP/repository only, no installs/cloud/push/contact/publication/reset.

ExactQ/width fit/word-wrap/amount-cut/startingstate/eligibility/seeds/D/margin
grid CLOSED. No width/quantile/initial/burnin/shortline/class/subset rescue.
Protocol/decision inexperiments; preregistration/qualification/codefreeze in
data/metadata; every cohort, width receipt, audit and seal inresults/E1145.
