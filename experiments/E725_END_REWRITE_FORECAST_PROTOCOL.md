# E725 — Fixed source-group end-rewrite forecasting control

16 October 2026. Register AFTER E724 shape results, BEFORE new feature/rule
extraction or fitting. Adaptive external TRAIN development, not untouched
validation, native decoding or a complete Sanskrit phonological model.

Question: can a small learned choice mechanism predict written forms, rather
than merely permit source-target alignments? ALL356 E723complete unflagged
pairs are forecast once with their entire declared source group excluded from
fitting. Supplied Unsandhied components/concatenation and source grouping are
ORACLE known inputs. Written FORM is the target, unavailable to that fold's
predictor. Keep all32changed/324unchanged examples, all6target groups and
related source uncertainty. Original flagged/incomplete/empty/refused inputs
remain retained, but are NOT relabeled as trusted forecast targets.

Exactly THREE predictors, no search/tuning:
- ID: return unchanged concatenated input.
- END_GLOBAL: learn first-character and last-character output strings from
  eligible fitting pairs, keyed by side and that input edge character.
- END_CONTEXT: use the matching neighbor-context count cell if it has at least
  TWO fitting occurrences; otherwise use END_GLOBAL. No minimum relaxed later.

Training decomposition: for input length>=3, protected core=input[1:-1].
Find ALL occurrences of that exact core in written FORM permitting a prefix
of0..3codepoints and a suffix of0..3codepoints. Only EXACTLY_ONE such placement
supplies a training prefix/suffix emission. Otherwise record SHORT_INPUT,
NO_DECOMPOSITION or AMBIGUOUS_DECOMPOSITION and do not choose a convenient
alignment. These are training eligibility conditions; every target remains in
evaluation. No edit-distance alignment, dictionary, normalization, vowel
insertion/deletion rule or target-aware forecast selection.

For a forecast input length<3, return ID with SHORT_INPUT fallback. Otherwise
predict prefix + unchanged core + suffix. At each edge, choose the most frequent
emission in its fitting cell. Ties prefer the unchanged input edge if among
the tied emissions, then shorter emission, then literal Unicode order. With
no fitting global cell, emit that unchanged edge. Counts are occurrence counts,
not type/family-weighted independent evidence. This deterministic predictor
is not claimed to be a normalized language likelihood.

Neighbor feature: first/last ONEcodepoint of adjacent supplied U input at the
same source block, only when that neighboring token is COMPLETE_UNFLAGGED and
the block has EXACT_SOURCE_LAYER_AGREEMENT. Otherwise use explicit UNKNOWN.
At the first/last outer token of a source block use START/END sentinels.
For a source-layer-difference block use UNKNOWN on both sides; do not stitch
through missing/refused source material. Context is derived from input-side
annotation only, never neighboring written FORM/LEMMA or protected sources.
END_CONTEXT key=(side,currentedge,neighborcodepoint_or_sentinel). Keep all
context availability and fallback reasons. Known inputs do not become decoded
plaintext; incomplete/flagged neighbor uncertainty is not silently repaired.

Build and freeze feature/target table before fitting. Freeze predictor code
before fit. For EACH held group, fit on ALL other target groups and retain
training decomposition dispositions, global/context emission counts and source
pair IDs, then save ONEoutput per target/model plus choice traces. No top-k
selection, checking target to choose rules or refit after seeing predictions.

Primary P1: END_CONTEXT exact-word correct count exceeds ID over ALL356targets.
Primary P2: at least ONEcorrect changed END_CONTEXT output has an input full
string absent from that fold's fitting target-input strings. Both required for
this bounded forecast gate. Outcomes can fail without refuting historical
word-junction mechanisms generally. No widening output length/context/minimum,
adding global-language prior, or changing target eligibility after failure.

Report all3models/group cells; overall and changed/unchanged exact counts;
seen/unseen input-string strata; improvements/losses versus ID; output changed
from input, correct/wrong rewrites and all fallbacks. Retain complete failures
and ambiguity, not just the32differences. No confidence/population claim; heavily
exposed TRAIN sources and possible text-family dependencies remain explicit.

Correctness fixtures: unique/ambiguous/absent core, short input, insertion/
deletion emissions, deterministic ties, context threshold/backoff, absent cells,
neighbor quality/gap sentinels, source-group exclusion, immutable inputs and
refusal of protected roles. Independent audit must not import new module;
reconstruct input-only contexts, all decompositions/counts/folds/predictions/
traces and summary gates from frozen source pairs. Check fitting group never
equals forecast group; target-only fields absent from prediction arguments.

GuardedCPU expectedseconds,600sphase/64MiBoutputs; freeze stages and seal after
guardsclose. No native/protectedtext/newsource/image/lookup/modelprior/keyscore,
GPU,Azure,install,reset,contact/publication. Source/wordcut/mask/radius/prior grids
stayCLOSED. Plain-language report required. Userroughly1%allowancegoal continues.
