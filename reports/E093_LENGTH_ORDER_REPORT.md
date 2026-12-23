# E093 — Contextual order evidence beyond fixed word-length patterns

Completed 2026-09-27, America/Chicago. Exploratory fixed-model control, with known identity key and supplied language. No native text or decipherment.

## Plain-language explanation

We made the shuffled reference passages more demanding: every position had to keep its original word length. Short words could move only into other short-word positions, and longer words into positions of the same length.

The models still usually prefer the real order. After allowing each reference to choose its best model, the real English order beats all99 references in65/65 beginning groups,64/65 middle groups and61/65 ending groups. Latin gives7/7,5/7 and6/7. Some results weaken, as expected, and all are preserved.

This means the score is detecting more than the short-word/long-word pattern in these known-language controls. It does not mean we have identified Voynich's language or can translate it. We now have a better-tested diagnostic to use cautiously in future work. Next we return to the ending-letter clue and quantify a consequence of the rare compatible symbol sets found earlier.

## Frozen stronger reference family

[Protocol](../experiments/E093_length_order_protocol_v1.md) freezes length-annotated candidate requests before scoring. Length is the original normalized word/cipher-slot length, including where the candidate set is UNK; it is never the length of the printed marker.

Within each E090 segment,99 seeded references shuffle candidate records only among equal-length positions. Token/candidate multisets, exact length sequence, paragraph/gap/32-word boundaries and source-group membership remain unchanged. All models share the permutations. Actual-order probabilities and paths match E091 exactly.

The primary statistic repeats maximum-ratio model selection across PREFIX/BALANCED/BIBLE separately for every reference, as E092 requires. Ranks use exact rational arithmetic, include ties conservatively and have minimum1/100. No acceptance cutoff or significance claim is introduced.

## Selection-aware comparison

| Query / position | Groups | Actual beats all99 unrestricted references | Actual beats all99 length-conditioned references |
|---|---:|---:|---:|
| Latin / beginning | 7 | 7 | 7 |
| Latin / middle | 7 | 6 | 5 |
| Latin / ending | 7 | 6 | 6 |
| English / beginning | 65 | 65 | 65 |
| English / middle | 65 | 65 | 64 |
| English / ending | 65 | 63 | 61 |

Across216 group/position comparisons,7 rank numerators increase (weaker separation),208 are unchanged and1 decreases. Different conditional reference families and finite Monte Carlo samples do not impose monotonic rank changes. All individual and model-specific rows remain available; no model-specific group is all-tied in this dataset.

## How much changed in the references

The following pooled reference-position fractions use PREFIX model candidate lists to distinguish moving token identities from changing actual candidate-list values. Identity movement itself is identical across models; value changes can differ because their dictionaries differ.

| Query / position | Token identities moved | Candidate-list values changed |
|---|---:|---:|
| Latin / beginning | 68.12% | 49.71% |
| Latin / middle | 64.37% | 42.74% |
| Latin / ending | 66.46% | 43.82% |
| English / beginning | 66.59% | 61.00% |
| English / middle | 66.97% | 59.35% |
| English / ending | 71.74% | 64.48% |

Repeated words, identical anagram candidates and UNK lists explain why moving an ID need not change the score input. Singleton length bins remain immovable. Every full permutation and group movement count is preserved, including duplicate/invariant cases. These percentages are descriptive dependent counts, not independent observations.

## Verification and interpretation

Independent reconstruction checks source lengths, request schemas, count-vector candidates, every conditioned permutation, exact full paths, rational group products, movement counts and per-reference model maxima. All137,100 paths (3,330,000 candidate positions),64,800 group scores,648 model rank rows and21,600 family selections pass. E091 actual ratios and all cross-model permutations agree exactly. Eighteen tests and4,881 prior unique hashes pass. [Validation](../results/E093/v1/validation.json).

Observation: natural controls often retain order separation beyond this fixed length-pattern reference. Inference: length sequence alone does not account for these model scores. Limits: languages/keys are supplied, dictionaries and works are narrow, formulas remain, and the null is conditional exchangeability within segments and lengths. Surviving this test does not reject every structured copying/generation process, identify a manuscript language or establish a correct reading.

## Next decision

Preserve this diagnostic without further score tuning. The next study returns to the user's final-letter clue: an exact upper bound on how many native training words can contain any compatible final symbol. It adds a quantitative consequence to E084's rare-set observation, without relaxing its model, choosing new symbol units or reopening native holdouts.
