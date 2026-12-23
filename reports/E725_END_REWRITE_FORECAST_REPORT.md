# E725 — End-rewrite forecasts fail to improve on leaving the supplied forms unchanged

16 October 2026. Adaptive external TRAIN source-group control, no native model.

## Plain-language explanation

**Question.** Can a model learn which word-end changes to make, rather than
merely find a permitted way to connect two already known strings?

**Approach.** Give it the unsandhied inputs and explicit annotation-quality
information. Train on other source groups and predict one written form for
each of356fixed targets. Compare a global end-rule model and a neighbor-context
model with simply returning the input unchanged. Keep all unchanged examples
as well as all32actual changes.

**Finding.** The simple model did not learn useful transfers. Identity and
the global end model each get324/356right; the context model gets320/356.
Neither end model predicts any actual changed target correctly. The context
model makes five wrong rewrites, spoiling four forms identity already got right.

**Why it matters.** Good-looking overall accuracy would hide the failure:
most inputs need no change. The previous transformation-shape fit is therefore
not enough to build a working choice mechanism. This particular forecaster
does not qualify for native decoding.

**Limits.** The words and component divisions were supplied, and the data were
already exposed training material. Annotation-quality metadata is another
oracle input. This is not reading an unknown language, an untouched validation
test or a complete sandhi grammar. The negative result does not reject every
word-junction mechanism.

**Next step.** Diagnose the frozen errors without refitting: distinguish an
unrepresentable target, missing fitting emissions, sparse contexts and a wrong
majority choice. Use that result to decide what new source/mechanism evidence
would be needed; do not relax this model's rules to improve its score.

## Fixed design and complete outcomes

The [protocol](../experiments/E725_END_REWRITE_FORECAST_PROTOCOL.md) was
registered after E724shape results and before features or fitting. All356
complete unflagged E723pairs are evaluated, including32changes and324identity
cases. Six source groups are each excluded completely from that fold's fit.
Targets are never passed to the prediction function. Flagged/incomplete source
pairs remain retained; they do not become trusted target labels.

The protected input core is everything except the first/last codepoints.
Only a unique target-core placement with prefix/suffix lengths0..3 supplies
training emissions; every exclusion and ambiguity remains recorded. At forecast,
short inputs fall back to identity. Global cells use side/input-edge character;
context cells also use a neighboring supplied input character or explicit
sentinel and require at least two fitting occurrences. Ties prefer identity,
then shorter emission and Unicode order. No parameters were retuned.

| Predictor | Exact targets | Changed targets correct /32 | Unchanged correct /324 | Unseen-input correct /291 | Wrong rewrites | Losses vs identity |
|---|---:|---:|---:|---:|---:|---:|
| ID | 324 | 0 | 324 | 272 | 0 | 0 |
| END_GLOBAL | 324 | 0 | 324 | 272 | 0 | 0 |
| END_CONTEXT | 320 | 0 | 320 | 270 | 5 | 4 |

All356END_GLOBALoutputs equal identity. END_CONTEXTmakes five rewrites,
all wrong; one was already an identity error and four introduce new errors.
No unseen-input changed target is correctly rewritten. P1(context beats
identity)andP2(at least one correct changed unseen-input forecast)bothFAIL.

| Held source group (hash prefix) | Targets | Changed targets | ID correct | Global correct | Context correct |
|---|---:|---:|---:|---:|---:|
| 0ed7cce6746cf150 | 49 | 2 | 47 | 47 | 47 |
| 2bdbb155dd01c4eb | 22 | 2 | 20 | 20 | 19 |
| 406a2a201a68c182 | 2 | 0 | 2 | 2 | 2 |
| 4123cd5cb4aa7cc2 | 51 | 11 | 40 | 40 | 38 |
| b510e1221b70de4e | 49 | 17 | 32 | 32 | 32 |
| bb1d8d6b5a6e55f1 | 183 | 0 | 183 | 183 | 182 |

The [full summary](../results/E725/v1/summary.json) retains complete source
group identifiers and changed/unchanged×seen/unseen cells for every model.
Predictions are single outputs; no top-k result was selected using the target.
All six fitted count dictionaries, source pair memberships, decomposition
dispositions and choice traces remain saved. These are development forecasts,
not independent authors, untouched evaluation material or population estimates.

## Oracle-input and provenance qualification

Neighbor LETTER values come from supplied unflagged U annotations. Their
availability additionally uses the registered source-layer agreement field:
that QA flag was computed by comparing provider comments with written-FORM
reconstruction. It is therefore additional supplied oracle metadata, not a
feature obtainable from unknown ciphertext alone. The original feature receipt's
“input only” wording must be understood at the neighbor-character level,
not as a claim that all QA metadata is independent of written sources.

This qualification is retained in a separate provenance note.
The registered algorithm and outputs are unchanged. No target string enters
the prediction API, but the supplied words, group assignments, flags and QA
mask together define this conditional task. The result does not establish
unknown-text generalization or a language model suitable for key selection.

## Scientific verification and decision

Eighteen correctness fixtures cover decomposition/ambiguity, empty emissions,
ties, context thresholds, fallback, group exclusion, neighbor quality/edges,
source gaps, protected roles and immutability. The independent audit
does not import the new forecaster. It reconstructs all input contexts,
training decompositions/counts, six group exclusions,1,068forecasts and choice
traces, all strata and both failed gates. Every source/feature/fit/output
binding is preserved. Feature/target tables were frozen before natural fitting.

Do not promote this model, enlarge its context, lower its support minimum,
change source eligibility or refit old Sanskrit priors after failure. A frozen
failure attribution can identify which requirement was missing without changing
the test. A genuinely different forward model needs source/mechanism evidence
and a separate prediction, not just another parameter setting.

All guards closed without physical disk events. No native/protected text,
source acquisition, image, lookup dictionary, language/key score, prior fit,
GPU/Azure, installation, reset, contact or publication occurred. All original
source layers and earlier closed grids remain unchanged. This forecast grid
is CLOSED; no language, sounds, meanings or decipherment follow.
