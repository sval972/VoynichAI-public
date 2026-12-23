_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1112 — Productive q decoration versus a compact lexical boundary predictor

Prospective26October2026. New TRAIN-only full-word question after E1109's TRAIN
constraint and separately frozen E1111transport. E1111source budget is closed;
no VALword, group-specific outcome or numerical effect designs any feature here.
All choices below derive from E1109TRAINq stripping/roles, E005/E006lexical
mixtures and E263/E328qualified proper EOS/backoff arithmetic. No old f/p,
copy/edit, q/y tuning or held-out grid is reopened.

## Decision and explicit rivals

Does treating q as a productive optional decoration of a reusable remaining
word improve complete-word prediction, beyond simply adjusting the first-q
probability of a strong whole-word prior? Conditional table fit is insufficient:
every generated word and choice must have a normalized probability, with
length/stopping/lexical uncertainty charged. No semantic stem identity is assumed.

Four fixed models: RAW proper lexical+stopped-unit prior; RAW_QY its normalized
first-q-event boundary adjustment (compact benchmark); WORD_Q productive base
prior plus q choice independent of the previous word; LOCAL_Q same base/channel
with previous-y context. WORD_Q/LOCAL_Q are substantive competing conditional
production laws; RAW_QY tests whether productive factoring buys anything beyond
the already established boundary relation. No language/decoder claim.

## Population and supplied information

Unchanged E030strict TRAIN native ZL/IT in EVA/STA, E005five physical-group folds.
Score all non-initial tokens; preserve exact row/locus/index/page/group and source
checksums. Roles SECOND/INTERIOR/LAST exactly E1109. Previous-ending y flag is
observed history, not a fitted held-group feature. No source/raw/full corpus,
VAL/FINAL/providerTEST or new image access. No word removal/exclusion from scoring.

Each model predicts a nonempty **unit-word sequence** with EOS; no target length,
complete word or target base is supplied. Word/line boundaries, number of slots,
roles and each line's original first word are supplied for generation. These
are conditional writing models, not full continuous-text generators. EVA uses
25fixed basic units; STA uses the existing E712native fixed alphabet. All models
within a view target identical sequences. STAprobabilities normalize over supplied
unit sequences, not all decoded EVAstrings or latent segmentation paths; generated
sequences are not silently re-encoded, joined or normalized. Physical units unknown.

## Proper prior and fixed budgets

For each role fit a stopped order2unit LM with explicit EOS, left-padded START.
Use the qualified three-level count hierarchy: role unigram additive1/10on
alphabet+EOS, role+previous-unit strength20backoff, role+previous-two strength20.
At the first position renormalize to non-EOSunits; canonical-base prior also
forbids first q. Thereafter use the complete normalized EOSlaw. Positive finite
EOSlower bound after the first unit proves almost-sure stopping; count length
generation and first-position renormalization in every score.

Each word prior is1/2empirical fitting-role whole-word distribution plus1/2LM;
if the role has no empirical support, use the LM alone. RAWfits original words.
The BASEprior fits only supported canonical bases (defined below), using the
same mixture/order/strengths. Use every fitting occurrence with its frequency;
no external dictionary, selected vocabulary, optimization or capacity sweep.
Record all count/vocabulary dimensions; equal recipes do not prove equal capacity.

RAW_QY: compute RAW's exact mass Mof first-q words (empirical+LMfirst marginal).
For role and previous-y flag b, p=(Nq+20M)/(N+20)from fitting original words.
Multiply RAW(word)by p/Mif its first unit is q, otherwise(1-p)/(1-M).
This normalizes over complete words, not merely initial letters. No future
length is supplied, unlike older conditional-length boundary diagnostics.

Canonical support: word not beginning q has base=word,Q=0; a single leading q
followed by a non-q unit gives base=word[1:],Q=1. qalone and qq-leading words
have no channel preimage, remain counted and receive RAWfallback. BASEgenerates
nonempty sequences with first!=q; inserting0or1q gives a unique surface preimage.

Prefix channel: role pooled q rate Beta(1/2,1/2)on supported fitting occurrences.
WORD_Q q probability for(role,generated first-base-unit) uses strength20backoff
to that role rate. LOCAL_Q adds previous-y flag to the same cell and backs off
to WORD_Qwithstrength20. The first base unit is generated, not an evaluator oracle.
For both productive models, complete probability is
1/2RAW(word)+1/2BASE(base)P(Q|role,first(base)[,b]); channel term0if unsupported.
This fixed RAWfallback gives every nonempty word positive probability and charges
the channel/mixture. Do not tune weights or remove exceptions. Sum of all paths
is elementary because the canonical preimage is unique in the channel branch.

## Frozen empirical endpoints and joint generation

Primary LOCAL_QoverRAW_QY whole-word log-loss gain: equal-physical-group mean
random.Random(1112)reset perview; fixed out-of-fold scores/no refit. Show pooled
gains and every group/fold, including negatives. These are adaptive TRAIN ranges,
not fresh-confirmation intervals or language probabilities.
Secondary LOCAL_QoverWORD_Q equal-group gain must be>0 in all4views.

Generate two fixed repetitions perheld fold/model/view on the unchanged original
line templates, using generated previous-word endings after the supplied first
word (no teacher-forced internal history). Seed1112000+1000000*view_index+
100000*model_index+100*fold+rep, fixed view orderZL_EVA,ZL_STA,IT_EVA,IT_STA,
model orderRAW,RAW_QY,WORD_Q,LOCAL_Q. Stop each word by its EOSlaw. Cap256units
pergenerated word; a cap hit censors the line/remaining trajectory, never truncates
and pretends success. Preserve all partials/censors; joint generator result is
unassessable if any censor occurs, without changing the probability law.

Joint checks: in both repetitions, LOCAL_Qgenerated q-rate after y minus after
not-y must bepositive and exceed WORD_Q's corresponding difference in all4views.
For each physical group, recurrence R=1−number_of_distinct_noninitial_unit_words/
number_of_noninitial_slots. Compare mean absolute group recurrence error against
observed TRAIN R. LOCAL_Q's mean error over the two fixed seeds must be no more
than RAW_QY's+0.02in all4views. Show every model's q rates, reuse errors and group
counts; no selected seed or metric substitution. These are model diagnostics,
not independent manuscript discoveries or historical model acceptance.

Joint support requires primary, secondary and both generation checks. Failure
closes this fixed full-word factorization, not all q-conditioned writing or
E1109/E1111's separate conditional findings. A positive joint result prioritizes
this conditional model for another independently justified test, not translation.

## Qualification, audit and finite execution

Source-free checks: exact normalized conditional rows, first-position restrictions,
EOSstopping bound and finite-prefix mass conservation; lexical mixture mass and
role-empty fallbacks; RAW_QYevent renormalization; both q-emission choices and
unsupported exceptions; exact base preimage; snapshot/count/group isolation;
independent toy full-word densities and deterministic seeded generation. Reuse
existing qualified stopped-model math/tests, no generic decoder challenge.

Freeze protocol/inputs before implementation, code/tests before fitting. Independent
audit reconstructs source/group/roles/counts, checks every exact whole-word density,
all fold/group/bootstrap endpoints and full seeded generation/metrics, using a
separate implementation of the same explicit equations. Do not import production
analysis functions. Preserve shared assumptions and program non-independence from
historical truth. No original input normalization or failed/partial repair.

CPU expected2–6minutes perphase, hard900s/phase,64MiB outputs. Checkpoint each
completed fold/view and generation file, no automatic restart/cap extension.
Notify before run; basePython313-B-Xutf8/no bytecode/projectTEMP. No GPU/cloud/
install/contact/publication/reset. Plain-language report, local commit and the
next six-block strategy review follow verification; do not stop just at milestone.
