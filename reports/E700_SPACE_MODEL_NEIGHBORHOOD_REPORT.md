# E700 — Does a space-aware model prefer the true key locally?

## Plain-language explanation

**Question.** Before another large decoding search, does a model prefer the known
true key over every nearby wrong key?

**Approach.** We trained a separate character model that sees spaces during
training, but considers all possible space placements when scoring an unspaced
passage. We compared it with the unchanged continuous-text model. On four new
fixed passages, we supplied the true key only to generate a diagnostic set:
every possible single letter swap or replacement with an unused letter. Both
models scored every candidate before the teacher labels were used for comparison.

**Findings.** In both longer passages, the space-aware model prefers the true key
over every tested neighbor. The continuous model does this in one of the two.
Both models still prefer some wrong neighbors in both short passages. The
space-aware model has more wrong neighbors on those short passages, so this
is a limited benefit rather than uniform improvement.

**Limits.** We used the true key to define the neighborhood. This is not key
recovery, an exhaustive search, or a Voynich reading. Beating all nearby keys
does not prove that a more distant wrong key cannot score better. All passages
come from one already exposed development source, with known language/alphabet.

**Next step.** Qualify a bounded search using the space-aware objective, then
test unanchored recovery prospectively on new longer controls. Keep the short
failures and earlier wrong preferences; do not retune these models to them.

## Fixed design

[Protocol](../experiments/E700_SPACE_MODEL_NEIGHBORHOOD_PROTOCOL.md).
BASE_CONTINUOUS_M2 is unchanged E695 M2: first20,000 medical WORDs,834 joined
blocks,87,574 characters. WORD_SPACE_M2 uses exactly the same word blocks with
one ASCII space between successive words:106,740 characters including19,166
inserted spaces. Both use fixed order2/alpha1/10/BOS/EOS/UNK. The new model has
891 observed contexts. No dictionary, order, smoothing or precision tuning.

Models and two seed700 private codebooks were frozen before parsing new source
starts100000/120000, nested24/240-word windows. All480 unique WORD spans and
original cuts are preserved. This is constructed DEVELOPMENT, not new blind
data or a revision of the historical source transcription.

Teacher key plus every distinct one-move injective neighbor is generated.
Moves swap two observed values or replace one by any unused DESIGN letter;
unused values are retained, no unobserved cipher padding. Candidate order is
shuffled prospectively and the scorer receives candidate IDs/text only. Teacher
labels, mappings and original cuts remain in a separate evaluation file.

BASE uses exact rational scores. WORD_SPACE sums over all admissible missing
spaces using fixed256-bit conservative intervals. Models have different observed
string contracts and alphabets; raw likelihoods are not compared across models.
Only teacher-relative order within each model is examined.

## Results

| Window | Words | Letters | Neighbors | BASE better wrong neighbors | SPACE better wrong neighbors |
|---|---:|---:|---:|---:|---:|
| 100000 | 24 | 119 | 594 | 3 | 7 |
| 100000 | 240 | 1,112 | 630 | 0 | 0 |
| 120000 | 24 | 93 | 575 | 7 | 9 |
| 120000 | 240 | 985 | 630 | 2 | 0 |

All other neighbors are strictly worse than their teacher. There are no exact
BASE ties or unresolved WORD_SPACE interval overlaps in these actual comparisons.
All2,433 candidate texts,4,866 model scores and2,429 distinct neighbor comparisons
per model are retained. No phase/storage censor or unprocessed window.

BASE has12 strictly better wrong-neighbor witnesses across three windows. SPACE
has16 across two short windows. Each such witness proves that the teacher is
not that model's global maximum. Conversely, all neighbors below teacher proves
only a strict local maximum in this particular one-move neighborhood. No global
optimum, uniqueness, recovered key, inferred word division or meaning follows.

The long/short conditions are nested and dependent, with differing observed
alphabets/content. This is not a controlled causal length effect or a general
accuracy estimate. The longer-window local result motivates a prospective search
test; it does not establish model adequacy on other sources or on Voynich.

## Qualification, independent audit and role clarification

Twelve neighborhood fixtures and409 teacher keys/34,227 exhaustive pair checks
establish that all and only distinct one-move neighbors are generated. Separately,
12 coarse-grid oracle fixtures and all18,432 E699 bound questions show exact
endpoint/exponent/diagnostic agreement with an independently coded Fraction-grid
evaluator. Both qualifications precede new source preparation.

The actual audit independently reconstructs both training count tables, all raw
selected WORD spans, codebooks, teacher round trips, complete neighbor sets,
shuffle order and candidate text. Every BASE probability is checked with direct
rational products; every WORD_SPACE bound is checked with the separate Fraction
grid. All teacher-relative classifications and summary counts are checked.

Outcomes,
all better/equal/unresolved witnesses,
summary,
independent audit.

[Integrity-read clarification](../experiments/E700_INTEGRITY_HASH_ROLE_CLARIFICATION.md):
binding verification hashes raw truth bytes. Older receipts saying truth files
were not opened overstate physical file isolation; their accurate scope is no
truth parsing or teacher input to pure inference. Original receipts remain
unchanged. E700 records raw integrity reads separately from semantic label use.
Its oracle neighborhood construction is explicit and not represented as blind.

The independent audit confirms all2,433 candidates/both scores in about88seconds.
Production scoring takes about36seconds locally; all windows checkpointed.
All storage guards physically clean. No native/protected text, new source,
image, GPU, Azure, external contact, publication or reset. This fixed diagnostic
grid is closed; no model/precision/window/neighbor rescue follows.
