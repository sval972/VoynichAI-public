# E695 — Exact partial-key recovery without a dictionary

## Plain-language explanation

**Question.** Can a character model recover hidden letter mappings without
requiring every original word to appear in a dictionary?

**Approach.** We trained two fixed models on the first 20,000 words of the
existing medical source. One uses letter frequencies; the other also considers
the preceding two letters. We removed word breaks from two new fixed passages,
encoded each with a private letter key, and supplied most of that key. We then
checked every possible assignment of four or eight hidden letters. Training,
models, inputs and predictions were frozen in stages before answer evaluation.

**Findings.** The context model uniquely selects the true key in all four
partially hidden cases. The frequency model never uniquely selects it in those
four cases: one has a tie including truth; the other three prefer wrong keys.
Every candidate score was independently checked. This is a limited positive
result: context can recover some missing mappings without a word dictionary.

**Limits.** There are only two underlying passages, with many supplied mappings.
This is constructed text from an already exposed source, not an authentic
cipher solved independently. The fully hidden conditions were too large and
were explicitly not run. Neither word breaks nor meanings were recovered.
No Voynich language, sound, letter value or translation follows from this.

**Next step.** Develop and qualify a bounded heuristic for unanchored literal
keys, then test it prospectively on new fixed known-source controls. Such a
search would report its best found candidates, not claim exhaustive uniqueness.
Do not raise this experiment's limits or retry its unrun conditions.

## Fixed design

[Protocol](../experiments/E695_DICTIONARY_FREE_PARTIAL_KEY_PROTOCOL.md).
DESIGN indices0..19999 are joined in consecutive 24-word blocks (final block8):
834 training strings, 87,574 characters. Alphabet36 plus EOS/UNK. Both models
use unchanged E684 alpha1/10 exact rational probabilities, BOS/EOS and fixed
orders U0 and M2. There is no order, smoothing or threshold search.

Seed695 opaque codebooks and trained models were frozen before parsing the
new windows40000..40023 and50000..50023. Their 24 words contain respectively
91/96 letters and 22/28 observed cipher units. Both fit the DESIGN alphabet;
no replacement or expansion occurred. Raw byte spans, original cuts and the
teacher mappings are retained separately from solver requests.

One literal character per cipher unit, injective mappings, no NULL/COPY or
variable-length emissions. All candidate texts within a query have the same
length. At K4, 18/24 observed mappings are supplied for the two passages; at K8,
14/20 are supplied. Unknown symbols can use every withheld DESIGN letter,
including values unobserved in that passage. There is no dictionary or target
input. These are explicit oracle-assisted controls, not discovered anchors.

## Exact outcomes

| Passage start | Hidden letters | Candidate maps | U0 teacher rank | M2 teacher rank |
|---|---:|---:|---:|---:|
| 40000 | 0 | 1 | 1 | 1 |
| 40000 | 4 | 24 | 3 | 1, unique |
| 40000 | 8 | 40,320 | 2,499–2,500 | 1, unique |
| 50000 | 0 | 1 | 1 | 1 |
| 50000 | 4 | 24 | 1–2 | 1, unique |
| 50000 | 8 | 40,320 | 3,137–3,144 | 1, unique |

Ranks include all exact score ties. Both K0 cases are supplied-key round trips,
not missing-key recovery. Among four genuine withholding conditions M2 uniquely
prefers truth4/4; U0 uniquely prefers truth0/4. The U0 first-place tie at second
passage K4 includes truth and one wrong map. Across dependent conditions there
are 12 U0 top wrong maps and zero M2 top wrong maps. These small paired controls
do not estimate general decipherment accuracy or establish calibrated confidence.

The ALL candidate counts are exactly
4,267,040,815,660,094,258,282,496,000,000 and
9,226,024,969,987,629,401,488,081,551,360,000,000. Both exceed the registered
100,000-map cap, so both are `NOT_RUN_COMBINATORIAL_BUDGET`, before enumeration.
That is a computation policy, not a proof that recovery is impossible.

All six bounded conditions complete: 80,690 observed maps and 161,380 exact
model scores. No partial phase, time/storage censor or unprocessed condition.
Only observed keys are counted; unused letter values remain candidate values,
not fabricated observed symbols. Equal score is distinguished from equal text.

## Verification and preservation

Twenty-four focused fixtures and 1,024 source-free questions pass. The latter
contain 6,213 full injective maps/12,426 model scores, independently checked by
Cartesian enumeration and direct probability products. All ties, unused values,
code-label relabelings and oversized-search refusals are preserved.

The actual audit independently reconstructs training strings and exact count
tables from E651 raw WORD spans, checks selected source bytes, seeded codebooks,
domains, original cuts and teacher round trips, and independently backtracks
through every bounded candidate map. All 161,380 scores, maxima, tie sets,
teacher ranks and winner classifications agree. Predictions were frozen before
truth evaluation. No target-dependent model modification occurred.

The production scorer multiplies unreduced count factors and reduces once;
the independent scorer multiplies already reduced probability factors before
final reduction. Both return exact rational values. No floating comparison,
beam, frequency pruning or length normalization enters these decisions.

Search took about34 seconds locally. All output batches of at most1,000 maps
are retained. The 600-second phase and256MiB limits were not reached. All
storage guards were physically clean. No native/protected text, new source,
image, GPU, Azure, contact, publication or reset was used.

Outcomes,
top keys and strings,
summary,
independent audit.

## Interpretation

Observation: M2 is uniquely correct on these four bounded partial-key controls
without a word dictionary. Inference: a frozen local context model can overcome
the hard word-coverage failure in this limited constructed setting. Hypothesis:
a bounded search over unanchored keys may find useful candidates; this experiment
does not test it. The E693 grid and this exact grid are closed. No change to
older negative Sanskrit/prior results, or to any native hypothesis, is implied.
