# E1108 — Does the established junction effect transfer across a line boundary?

Prospective 26 October 2026, after verified E1107. H002/H004/H006; conditional
TRAIN comparison, not physical/temporal certification. No new external source,
raw corpus, image or held-out text is admitted. Prior work review: E002/E030/31
establish line-position effects; E107/E128/E713 concern within-line junctions,
not a state continuation through consecutive line boundaries. E022/E188 and
E340/346 preserve line barriers. Registry keyword review finds no completed
cross-line transfer test, which is not proof of worldwide novelty. E109's prior
art review remains authoritative for the broad boundary relation.

## New premise and rivals

The physical line is a potential production reset. **RESET** predicts a line's
first q-event using lengths and cross-line fitting frequencies, without the
preceding line's final y-event. **CONTINUE** transports the conditional odds
shift learned from within-line y/q behavior, recalibrated to the cross-line
base rate. A universal same-junction rule predicts positive transfer; a line
reset predicts no benefit or a penalty. This is a new boundary type and fixed
transport prediction, not another q/y pair/lag/strength tuning round.

Keep E030 strict ZL/IT native TRAIN, EVA/STA separately; same source bindings,
E005 physical-group folds. EVA y/q, STA A2/D1 are the existing fixed diagnostic
units. All boundaries supplied; no meaning or historical glyph equivalence.

## Eligibility and isolation

Read metadata before text. Within a page/witness, parse the numeric suffix of
each locus_id; reject duplicate numeric identities. A cross-line candidate
requires exactly n and n+1 both eligible in the existing strict archive, same
page/group/source hash, increasing original source-line offsets, each P0/P1,
neither linked/invalid locator (=,~,&,/,!). Exclude a transition if the first
line is paragraph_end or second paragraph_start. Missing/ineligible line n+1
is a barrier, never jump to the next available line. Last word of n predicts
first word of n+1. Preserve candidate/exclusion/support metadata. Recorded
line numbering/order remains a transcription proxy; no physical audit claimed.

Fit and score all ordinary within-line word boundaries as the fixed positive
transportability check. No layout/word filtering for attractive outcomes.
Same lengths c=(min(3,len(previous)),min(3,len(target))) for within/cross.
No new physical-group split, witness merging or uncertain-space repair.
Readiness: at least100eligible cross-line transitions and10groups in **each
witness**. If unmet, park effect estimation, retain support and no relaxed gate.

## Exact binary models

For each boundary type T and fitting fold, U_T=(qcount+1/2)/(N+1).
p_T(c)=(qcount_T,c+20U_T)/(N_T,c+20).
p_T(c,b)=(qcount_T,c,b+20p_T(c))/(N_T,c,b+20), b=previous y-event.
All models are normalized binary q/not-q laws. Supplied lengths, line positions
and same-page record adjacency make them conditional, not full text generators.

RESET=p_cross(c). CONTINUE applies the fixed within-line odds multiplier
R=odds(p_within(c,b))/odds(p_within(c)) to RESET's odds:
p_continue = p_cross(c)R / (1-p_cross(c)+p_cross(c)R).
ADAPT=p_cross(c,b) is a separately labeled fitted diagnostic, not substituted
for a failed transfer result. Within-line check compares p_within(c,b) with
p_within(c). Only other-fold TRAIN fits counts; keep all support/fallbacks.
All probabilities can be audited as exact Fractions; no fitted temperature,
intercept, regularizer, boundary crop, pair, seed or margin search.

## Endpoint and finite decision

Primary CONTINUE-over-RESET equal-physical-group mean log-loss gain, bits per
cross-line q-event; also show pooled gain, groups, folds, rates, c/b support.
Positive transfer requires >0.01bits and positive2.5%group-bootstrap bound in
all4views. Reset preference requires <-0.01 and negative97.5%bound in all4.
Otherwise report inconclusive, including consistent small signs. Interpretation
requires within-line gain >0 in all4views; failed positive check makes the
transfer criterion unassessable for the intended mechanism, not reset evidence.
ADAPT-over-RESET and CONTINUE-over-ADAPT are descriptive secondary diagnostics.
Use2000whole-group resamples, random.Random(1108) reset perconfiguration;
same draws for all contrasts, linear2.5/97.5quantiles, no refits. Ranges omit
adaptive/model-fitting uncertainty and are not historical-mechanism probabilities.

All results adaptive TRAIN. A reset preference constrains the universal
imported-odds rule; any grammatical/layout/end-word changes could cause failure.
It does not identify null text, semantic structure or actual pen movement.
Positive transfer would motivate distinct confirmation; no protected data opened.
Close this fixed boundary/transport grid at completion; no gate/parameter rescue.

## Qualification, resource and preservation

Source-free tests: consecutive/gapped/duplicate/reordered records, page/group/
paragraph barriers, exact probabilities and all-zero/all-one/unseen cases;
balanced authored continuing/reset controls distinguish the transported odds
law while changing baseline prevalence. No corpus-building or generic puzzle.
Independent audit separately rebuilds boundary identities and every fitted count,
all Fraction probabilities, group/fold summaries and bootstrap endpoints without
production imports. Freeze protocol/input hashes before analysis code, code/tests
before real scoring. Preserve all originals/partials with fresh output paths.
Use compact gzipped model snapshots, predictions, counts and support/exposure.
CPU expected<2minutes/phase, hard600s/phase/32MiB output cap. BasePython313 -B
-Xutf8/no bytecode/projectTEMP; no new runtime/install/cloud. Notify if needed
before long runs. Plain-language report, records, local commit and next decision.
