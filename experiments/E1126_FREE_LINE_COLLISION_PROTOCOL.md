# E1126 — Do the frozen line laws reproduce cross-line word recurrence?

31October2026, cycle5block5. Prospective before new sampling/recurrence code or
native generation. E1124/E1125complete sealed. No model or parameter search.

## Question and prior-work boundary

CONT predicts complete eligible lines better than RESET, including after common
selection normalization. Does either fixed short-context production law reproduce
exact word recurrence ACROSS lines when words, their counts, lengths and first
forms must all be generated? Independent local generation and a writing process
with persistent lexical/inventory preferences can differ on this observable.
The latter is an explanation class, not a newly fitted rival here. The explicit
two executable rivals are the unchanged CONT and RESET laws already compared.

E1112/E1118generated words on actual word-slot/first-word templates; their coarse
R=1-types/slots checks pass without establishing full generation. They included
empirical spelling mixtures. E1120–23supplied glyphstrings; E1124–25scored complete
lines but assessed no free-generation recurrence. This study supplies only the
number of line opportunities per physical group and the shared≥3word selection
event. It tests two actual manuscript-fitted laws; not a new hidden-state, memory
or copying model and not a reopening of E340/E346/E996failed mechanisms.

Candidate decision after E1125: (1) free-line recurrence SELECTED, explicitly
deferred in the bounded31Octoberpacket; (2) retune the winner's context/smoothing
REJECTED as no new premise; (3) physical E1119panel remains PARKED for failed
support, no source/crop retry. At most three questions; no new retrieval needed.

## Inputs, scopes and immutable models

Only sealed E1124/E1125models/results, E1122derived TRAIN stream/cut/identity
records and the already-linked E1120TRAINfold model count snapshots required for
RESET's unchanged word LM. No originalE030raw/sourcecache or image, VAL/FINAL/
providerTEST, closed sourcebody or E1117quarantinedunit. Keep witnesses separate,
originalfivephysicalgroupfolds. Verify hash/source-index/fit-group isolation.
Reconstruct fixed rows from frozen counts, no estimator updates or refitting.

CONT is exactly E1124's LINEcharacter/SPACE/EOS law with valid-space support and
initial nonempty glyph law. RESET is exactly E1122's geometric wordcount with
LM_ONLY_QYword spelling: stopped ALLrole character word LM; first-q event mass
for initial word=frozenMIXfirstmass; later word=frozenprevious-y target. Multiply
first-glyph LM probabilities by target/M if q and(1-target)/(1-M)otherwise.
All other word rows/EOS unchanged. No empirical spelling draw or new q override.
Use exact rational probabilities and qualified integer-CDF/random primitives.
Both stop themselves; actual target glyphs/counts/first words are never inputs.

Generate a full line, then reject it if wordcount<3, retaining the full rejected
line. This exact rejection scheme samples each original law conditional only on
the common eligibility event E. Do not resample individual words, trim, impose
the actual wordcount, align target lengths or silently discard long attempts.
E1125's event probabilities provide independent selection context, not a tuned
acceptance rate or an alternate target. Other uncertain/physical eligibility
filters cannot be generated and remain a selected-population limitation.

## Fixed ensemble and honest censoring

39complete cohorts per model/view; each cohort generates the original number of
eligible line opportunities in every physical group using its original heldfold
model. Fixed views ZL_EVA,IT_EVA; models RESET,CONTINUOUS; folds0..4; reps0..38.
For each view/model/fold/rep use Random(1126000+1000000*view_index+
100000*model_index+1000*fold+rep). Visit held source_indices sortedascending.
Each generated accepted line is assigned that opportunity's identity; original
word/glyph count and first word do not enter generation. Do not choose seeds.

CONT draws the first glyph, then emits glyph/SPACE/EOS causally in option order
originalalphabet+SPACE+EOS, with post-SPACEglyph-only normalization. RESET draws
each first glyph from the adjusted exact first row in originalalphabetorder,
then qualified word LM rows including EOS; after each word EOS draw a geometric
stop with exact rho using qualified Bernoulli before the next word. Generation
order/primitive fixed before native so independent seeded replay is meaningful.

Cap4096rendered non-EOS events perattempt, with the next sampled event retained
if a cap is hit; max500complete rejected attempts peraccepted opportunity. Any
cap, phase/storage failure or unsupported output preserves original partials
and makes the overall registered generation result UNASSESSABLE. No truncation,
replacement seed, larger cap, continuation backfill or selective cohort removal.
Save ALL accepted and rejected spaced lines, identities, attempt order and censors
in per-fold/rep gzip checkpoints. Caches/TEMP/artifacts inside repository only.

## Observable, predictions and frozen outcomes

For each physical group with≥2eligible lines, compare all exact word pairs from
DIFFERENT lines. Numerator is number of equal-spelling pairs; denominator all
cross-line word pairs. For line word counters n_lw and N_l,

  equal_pairs=1/2 sum_w[(sum_l n_lw)^2-sum_l n_lw^2]
  all_pairs=1/2[(sum_l N_l)^2-sum_l N_l^2]; C=equal_pairs/all_pairs.

All words, including independently GENERATED first words, count. This probability
avoids the direct sample-size scaling of1-types/slots and excludes immediate
within-line succession pairs. It does not remove length/content heterogeneity or
every count-related influence. Preserve C, both integer counts, all line/word
counts and all spellings for audit. Coarse oldRmay be reported only descriptively,
not a replacement endpoint; no new stems/approximate matches or length filters.

Metadata inspected BEFORE registration: one single-line group each witness,
so Cprimary uses all42ZL/44ITgroups with≥2lines. Those two groups are retained
in all outputs and secondary line/count summaries, C=undefined. Do not create
new groups or drop low-collision/short/negative cases. Each group has the same
line opportunities in every cohort. Primary statistic is equal-group mean C.

For each model/view show observedC and the39cohort Cvalues, fixed median and
2.5/97.5percentile envelope (linear interpolation index38*q). Flag UNDER if
observed>upper AND observed-median>.001; OVER if observed<lower AND
median-observed>.001; otherwise NOT_FLAGGED_BY_THIS_CHECK. The .001 practical
margin means one extra matching pair per1000cross-line opportunities. This
finite plug-in reference envelope is not a calibrated historical hypothesis
probability, an interval including refitting uncertainty, or model acceptance.

For a model, SAME_DIRECTION_MISMATCH only if UNDER in BOTH witnesses or OVER in
BOTH. Report separate flags and every cohort/group, never pool witnesses as
independent replications. Bothmodels same-directionmismatch limits both fixed
local laws on this recurrence property. One mismatch and othernotflagged changes
relative priority for this target, not overall historical acceptance. Neither
flagged establishes only no detected practical discrepancy under this check.
Mixed/unassessable outcomes retained, no fallback endpoint or seed extension.

Secondary descriptive properties, all original groups: equal-group mean wordcount
perline, mean glyphcount perline and coarseR, observed and same39cohort envelopes.
Show selection rejection counts/rates byfold/model against E1125eventmasses. These
identify count/length/selection shortcomings and cannot rescue a primary mismatch
or establish that persistent lexical memory is uniquely required. No new test
of language, meaning, novelty, sound values or a historical encoding mechanism.

## Qualification, independent audit and resources

Freeze code/tests/auditor before first native draw. Qualify exact normalized first
q rows, raw/post-SPACE/EOS support and stopping, complete toy line probabilities
against qualified original laws, deterministic seeded producer/oracle replay,
rejection preserving whole attempts, forced cap/support failure, no targetcount/
length/firstword argument, exhaustive pair enumeration vs integer counter formula,
all-group/cohort conservation, fixed envelopes/flags/missingC and physicalfold
isolation. Reuse qualified CDF, independent rational rows and E1124/E1125records;
no new runtime stack or generic language puzzle.

Audit independently reconstructs actual line words from unchanged originalcuts,
recomputes integer collision pairs by a different accumulation over previous-line
counters, and replays every native draw from independent row equations/integer
choice. Accepted/rejected strings, censors, identities and paircounts exact;
floating aggregate metrics within1e-9. Check all39cohorts,5folds,2models,2views
and immutable oldsource/modelseals. Program replay is arithmetic verification,
not another human manuscript observation. Preserve technical/nonpasses honestly.

Local CPU, expected<8minproduction/<8minaudit, hard900s/phase/128MiBnewoutputs,
per-fold/rep checkpoint, no installation/network/cloud. Notifyduration/storage/
stopplan and checkactualusage before/after. Two prep-only blocks would force a
continue/park decision; this block must reach the bounded native comparison or
park the concrete dependency. Plain-language report, records/seal/localcommit;
cycle5block6strategyreview next, then continue while allowance remains. No push,
publication, contact, credit purchase/resetredemption/resetwait or scheduling.
