# E1116 — Fixed q/y gain on unseen spelling remainders

Prospective26October2026, before new novelty classification/outcomes. A diagnostic
of existing E1112 count snapshots and predictions, not a refit or rescue of its
failed productive-word factorization. E1112 original protocol/result/seal unchanged.

## Decision and prior-work check

Does the compact RAW_QY adjustment help when the target's exact spelling
remainder has not appeared among the model's fitting targets? A familiar-word-
memorization explanation of the observed predictive benefit differs from a
transferable endpoint regularity on this subset. This cannot distinguish
phonotactics, nonsemantic generation, grammar, shared notation or transcription.
An endpoint rule's successful transfer is not prediction of a new word's meaning.

E005/E006 examined generation novelty/lexical mixtures using supplied lengths.
E106/E128 known/unknown targets are unit-vocabulary statuses, not this full-word
base exclusion. E1109 conditions known repeated bases; E1112 scores all complete
words but did not partition unseen surface/base classes. E109 establishes broad
boundary prior art. No publication novelty or independent-confirmation claim.
This diagnostic is preferable to a new model coefficient or selected lag after
E1112/E1115 failures. No new source, protected body or literature reading.

## Immutable inputs and conservative novelty partition

Use all20 frozen E1112 model snapshots and matching20 prediction archives,
four views and original5TRAINphysical-group folds. Verify original manifest
bindings before reading. No regenerated probabilities, changed model, refitting,
held-out vocabulary use in feature design or further generation.

For each fold take union of all roles' fitting RAWwhole-word vocabularies W and
BASEcanonical vocabularies B, ignoring role to make novelty conservative. Both
are fitting-only counts, never updated as predictions are traversed. Canonical
preimage exactly E1112: no initial q=>word, one initial q then non-q=>word[1:],
q alone/qq-leading=>unsupported. EVA q / STA D1 remain separate unit conventions.

Four exhaustive classes in priority order:
1. KNOWN_SURFACE if exact word in W, including any known unsupported form.
2. NEW_UNSUPPORTED if absent W and no canonical base.
3. NEW_SURFACE_KNOWN_BASE if absent W and canonical base in B.
4. NEW_BASE if absent W and supported canonical base absent B.

No word or uncertain/unsupported case discarded from the full accounting. These
are transcribed unit-sequence identities, not a dictionary of meanings or certified
physical stems. A new base may use familiar units/substrings and a familiar
previous word/context; it is not complete cultural/historical novelty. Views
share manuscript evidence and reused TRAIN was selected adaptively.

## Frozen endpoints and accounting

For each saved prediction compute g=log2(P_RAW_QY/P_RAW). Since RAW_QY reweights
only the first-q event, the gain is exactly a binary-event likelihood ratio:
the remainder density cancels. Proper complete-word densities are preserved,
but no improvement to prediction of the unseen remainder itself is claimed.
This is a test of transferring the q/previous-y relation to that occurrence class.

Readiness:>=100NEW_BASEoccurrences and>=10physical groups in every view. No
gain summary if gate fails; retain classification/support/ledgers. If ready,
primary NEW_BASE mean g equal-weighted across physical groups with nonzero class
support must exceed .01bits/target and2.5%whole-group bootstrap bound>0 in all4.
2000fixed resamples via random.Random(1116), reset perclass/view. Groups lacking
class support remain explicit but have no imputed score. Frozen primary pass
=> UNSEEN_BASE_QY_TRANSFER_SUPPORTED; otherwise CRITERION_NOT_MET. No stronger
claim that a lexical mechanism is impossible, or that a full q-decoration model
has been rescued. No new protected evaluation implied by a positive TRAIN result.

Report every class's support, exact base/word counts, q/y cell counts, both
weightings/ranges/groups, including negative/empty classes. All other class
comparisons descriptive, no selected class substitution. Show exact saved RAW/
RAW_QY fractions and all target identities in compact ledgers. Independently
check binary-factor identity from fitting role/context counts and RAWq eventmass;
reuse prior exact word-density qualification, not another full model fit.

Conserve full scores: within each group, each class contribution is its gain sum
divided by the group's ALL-target count; average these over ALLgroups. Sum of
class contributions equals the original full RAW-minus-RAW_QY loss. Also conserve
token-weighted contributions and original E1112 n, group losses, roles and folds.
Novelty does not license dropping familiar losses to rescue the old model result.

## Qualification, audit and bounded run

Register all input/protocol hashes before code. Scientific source-free tests:
all four classes, q/qq/empty handling, union across fitting roles, unseen q variant
of known base, known unsupported priority, immutable fitting vocabularies,
representation separation, class/group conservation and bootstrap weighting.
Freeze code before reading classified predictions. Independent audit reconstructs
fold target vocabularies directly from E030 TRAIN, checks every original source
identity/fold/novelty flag and saved fraction, binary-factor identity from count
snapshots, all support/class/group/bootstrap/conservation decisions. No producer
classification/summary imports; reuse qualified E1112 oracle for exact first mass.
Shared source/units/equations disclosed, no independent visual certification.

Expected<30s CPU/phase, cap600s/32MiB. Checkpoint per view, compact gzip ledgers;
no restart/cap extension. No raw corpus/image/new source/VAL/FINAL/providerTEST,
network/install/GPU/cloud/contact/publication/reset. Plain-language report and
local commit; review scientific uncertainty before selecting any next action.
