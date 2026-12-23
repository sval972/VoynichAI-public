_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E695 — Prospective dictionary-free anchored substitution control

Motivation: E693 separates feasible teacher text, key recovery and word divisions.
Its fixed search grid is CLOSED. This new control does not retry its passages,
caps, dictionaries, NULL/COPY models or unsuccessful conditions. It tests whether
fixed character priors can recover limited missing letter mappings without a
hard vocabulary-membership requirement. No native transfer or language ranking.

Source: unchanged E653/LR077 exposed DEVELOPMENT. Training is exactly WORD
indices0..19999. Join each successive block of24 projected words, final block8,
into a separate training string; omit word gaps deliberately. Fit both U0 and M2
using the existing exact E684 implementation, pseudocount1/10, BOS/EOS/UNK,
36-character DESIGN alphabet plus EOS/UNK. Do not choose order/alpha/windows
after outcomes. Source already exposed; no blind evaluation claim.

Freeze training strings, models, DESIGN alphabet/frequencies and two private
seed695 opaque codebooks BEFORE parsing selected later word values. New fixed
windows40000..40023 and50000..50023. Preserve all raw word byte spans/cuts.
Unseen character=>NOT_READY_UNSEEN_LETTER; no expansion or replacement.

One literal-per-character bijection only; no NULL/COPY/chunks to confound the
length preference question. K0/4/8/ALL withhold decreasing DESIGN-frequency
letters, Unicode tieorder. Other letter mappings are strong supplied ORACLE
anchors. Unknown observed symbols admit ALL withheld DESIGN letters, including
ones unobserved in the passage; known alphabet values excluded as explicit
oracle knowledge. Only observed symbol mappings are searched/evaluated.

Pure solver receives units/domains and frozen count models, no truth, source
words, dictionary, seed, byte origins or cross-query key state. Enumerate
injective assignments in sorted observed-unit/Unicode letter order. For each
assignment decode and score BOTH frozen models with exact rational products,
including EOS. Uniform weight per observed map; report MAP preference, not
calibrated truth probability. No beam/log approximation/score normalization,
frequency pruning or answer-specific exceptions. Empty/invalid inputs rejected.

Eight conditions (two windows×K0/4/8/ALL), each scored by both models. Before
enumeration calculate exact observed-map count P(K,unknown_observed_units).
If >100000 retain NOT_RUN_COMBINATORIAL_BUDGET with count; do not partially
sample it, create anchors or raise cap. Otherwise enumerate all. Phase600s,
256MiB compressed artifact budget, marker cache/E695_STOP_AFTER_CURRENT_BATCH.
Persist each1000-map batch and summary. If phase/marker/storage limit reached,
retain partial ledger/incumbents as CENSORED, unprocessed IDs and next map index;
never claim global best/unique/rank from an incomplete condition. No automatic
resume or budget increase. Notify before long-capable actual scoring.

Before source preparation qualify new scorer/enumerator with>=16 fixtures and
probability implementation, including ties, duplicate score/text distinctions,
unused alphabet values, code-label relabeling and oversized-budget refusal.
Scientific code and inputs frozen before execution. Save exact score for every
processed map, top ties (all map IDs), text alternatives and winning keys.
Freeze predictions before loading teacher truth for evaluation.

Evaluation: observed-map exact recovery, correct letterstream separately, true
teacher score/rank (strictly greater count and coequal count), all top wrong
maps/texts, supplied-versus-inferred observed scopes. K0 is a roundtrip control,
not missing-letter recovery. ALL refusal is not evidence of impossibility.
No word-division/meaning recovery claim. Complete unique wrong preference is
possible and must be retained, not repaired. P1 roundtrip/domain correctness;
P2 exact exhaustive maximum/ties; P3 independent source/model/every-map score
and evaluation replay. No predicted accuracy or order superiority.

Independent audit reconstructs training/source windows from E651 raw spans,
checks raw bytes, model count tables/codebooks/domains, enumerates Cartesian
maps independently, verifies each exact score by a separately compiled scorer,
checks all winner/tie/teacher-rank decisions and censored/unrun scopes.
Report local timings only, no performance/novelty claim. Plain-language report,
state update, local commit. No native/protected/newsource/image/GPU/Azure/install/
contact/publication/reset. STOP physical Disk154/NTFS140 immediately.
