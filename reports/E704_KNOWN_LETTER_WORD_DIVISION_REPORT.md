# E704 — Word divisions with known letters and hidden reference cuts

## Plain-language explanation

**Question.** If the letters are already correct but all spaces are removed,
how much of the original word division can the model recover?

**Approach.** We supplied the unspaced letters of two new240-word passages.
The frozen model chose its best space placements before seeing the reference
cuts. We compared that fixed first choice with placing a space every four
letters, a period derived from training data, and with inserting no spaces.

**Findings.** The model finds428 of478 reference breaks, adds54 extra breaks
and misses50. It reproduces365 of480 reference word spans exactly. The fixed
four-letter baseline finds124 reference breaks and only25 exact word spans.
The model clearly uses useful context, but neither complete reference spacing
is its preferred rendering.

**Limits.** The letters were supplied; no hidden key or Voynich text was decoded.
Reference cuts follow our existing source WORD convention, not an independently
certified linguistic analysis. Correct mathematical optimization still prefers
some different divisions. This score is not confidence in a translation.

**Next step.** Test whether frozen learned keys predict new letter streams,
including abstentions for symbols never learned. Keep letter accuracy, word
division and meaning separate; do not tune this model to these reference cuts.

## Fixed design

[Protocol](../experiments/E704_KNOWN_LETTER_WORD_DIVISION_PROTOCOL.md).
Unchanged E700 WORD_SPACE_M2 and qualified E703 exact Viterbi-only reader.
New fixed source starts180000/200000,240 unchanged E653 WORD candidates each:
980/1,014 letters. The complete letters are explicitly oracle input; reference
spaces and word count are not passed to the reader. No dictionary, model update,
new alphabet or data-dependent baseline. Period4 is frozen from the training
mean87,574/20,000 letters per WORD, rounded to nearest integer.

Primary prediction is the first lexicographic globally best rendering. The full
tie count and first two cut witnesses are retained. A second witness is reported
only descriptively; it cannot replace the primary after seeing the references.
Predictions are frozen before labeled evaluation. Raw source bytes/cuts remain
unchanged and this entire work is exposed DEVELOPMENT, not a blind holdout.

## Results

| Method | Correct internal cuts | Extra cuts | Missed cuts | Matching word spans |
|---|---:|---:|---:|---:|
| Frozen space-aware M2, first witness | 428 | 54 | 50 | 365/480 |
| Training-derived period4 | 124 | 373 | 354 | 25/480 |
| No internal cuts | 0 | 0 | 478 | 0/480 |

The M2 method predicts484 word spans in total; period4 predicts499 and no-gaps2.
Matching word spans require both endpoints to match in absolute letter offsets;
repeated forms at different positions are separate occurrences.

Micro-averaged M2 precision is214/241, recall214/239 and F1=107/120. Period4
F1=248/975. No-gap precision is undefined because it predicts no internal cuts;
its recall and F1 are0. Undefined denominators are preserved rather than forced
to a success or failure score.

The original source-space rendering has strictly lower exact model probability
than the global Viterbi maximum in both windows. Thus the reference cuts are
not among the best renderings of this unchanged model. This conclusion uses
the exact original-rendering probability, not absence from two saved examples.
It is a statement about a model and reference convention, not linguistic
incorrectness of alternative word divisions. Exact full spacing recovery0/2.

## Verification and scope

Eighteen new metric fixtures check empty denominators, mismatched cuts, token
spans, strict offset validation, micro counts and exact matching. Independent
audit reconstructs all480 raw WORD spans/letterstreams and reference cuts,
recomputes the exact best rendering/tie count/witnesses with the reverse suffix
oracle, verifies the teacher probability with direct rational products, and
independently recalculates every baseline and per-window/micro metric.

Per-window metrics,
micro aggregates,
teacher membership,
independent audit.
All stored witnesses and predictions are retained. Their metrics do not describe
any unsaved members of a larger tied-best set.

Exact prediction takes about0.12seconds per window locally. All windows finish,
all storage guards are physically clean. Oracle letters supplied is distinct
from hidden reference-cut labels; integrity hashing can read label bytes.
No key recovery, native/protected exposure, new source, GPU, Azure, image,
contact, publication or reset. Fixed test CLOSED; no reference-specific tuning.
