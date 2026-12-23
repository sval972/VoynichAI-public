_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E685: small character errors can coexist with confident wrong readings

## Plain-language explanation

**Question.** How far are the known-key model's wrong lines from the published
answer, and can its confidence tell us which readings are safe?

**Approach.** Keep both E684 models and every prediction unchanged. Add up
the model probabilities for all distinct texts allowed by the supplied key,
then measure the share assigned to its favorite. Count character insertions,
deletions and substitutions needed to reach the unchanged published answer.
Keep all incomplete lines visible. This diagnostic was registered after E684,
so it is explicitly exploratory on exposed development material.

**Findings.** On 297 complete later-page lines, the context model makes 89
character edits across 11,725 answer characters: 0.76% error. The individual-
letter model makes 166 edits: 1.42%. Nonetheless, only 220 context-model lines
are completely exact. Two wrong later-page readings receive over 99% of the
model's conditional preference. Both miss one umlaut: “vorgangiger” for
“vorgängiger” and “nahern” for “nähern,” inside longer projected line strings.

**Significance.** The small model is often close when given a known cipher's
key, but being close and being exactly right are different achievements.
Even a strong score can choose the common spelling over the source answer.
We must retain alternatives and abstentions instead of promoting the favorite
to a proven translation. This is especially relevant to Voynich, where the
key and language have not been established.

**Limitations.** These character errors exclude 234 incomplete later-page lines,
containing 8,951 answer characters; their content is not read. The probability
share is conditional on this supplied relation and this small language model,
not a calibrated probability of historical truth. No threshold was fitted or
selected for deployment. The whole known-German source remains development
material. No Voynich reading or unknown-key recovery occurred.

**Next step.** Close this supplied-key prior diagnostic cycle. Use the preserved
positive control and confident errors to assess a more direct research step:
what survives when cipher choices are inferred rather than supplied, and what
evidence could establish a reading independently of a language-model score?
Do not increase model order or retune these exposed answers as a substitute.

## Fixed later-page results

Every threshold is inclusive and preregistered for this diagnostic. All 531
probe lines remain in each row's denominator; 234 source abstentions persist.

|Model|Conditional preference threshold|Accepted exact|Accepted wrong|Below threshold|
|---|---:|---:|---:|---:|
|U0|90%|39|9|249|
|U0|99%|39|0|258|
|U0|99.9%|39|0|258|
|U0|99.99%|32|0|265|
|M2|90%|132|10|155|
|M2|99%|57|2|238|
|M2|99.9%|43|0|254|
|M2|99.99%|39|0|258|

Zero observed errors at a stricter threshold is not a guarantee. Of M2's 43
accepted lines at 99.9%, **32 were already source-only singleton strings**;
only 11 require choosing among distinct possibilities. This distinction
prevents crediting the model for certainty supplied by the key itself.
At 99%, M2 adds 25 correct and two wrong choices beyond those 32 singletons.

|Character comparison|U0|M2|
|---|---:|---:|
|Computed complete probe lines|297|297|
|Their answer characters|11,725|11,725|
|Unit-cost character edits|166|89|
|Conditional character error|1.42%|0.76%|
|Completely exact lines|173|220|
|Incomplete probe lines, excluded from this CER|234|234|
|Their answer characters, unscored|8,951|8,951|

Across all exposed pages, U0 has 623 edits and M2 276 over 38,435 computed
answer characters; 810 incomplete lines and 28,872 characters remain unscored.
These are conditional error totals, not overall manuscript reading accuracy.
The single source-relation disagreement on page 51 remains unaltered.

The two >99% probe mistakes are rows 1394/page 83 (99.0631%) and 1590/page 94
(99.7342%). Their references remain legal supplied alternatives, with eight
and four distinct possible strings respectively. The audit retains full line
strings, exact rational preferences and source references. There is one other

## Distinct texts, exact arithmetic and independent checks

The producer builds an epsilon-NFA for projected source outputs, determinizes
it, and sums frozen LM probabilities over its distinct accepted strings,
including EOS. An accepted prefix can coexist with longer accepted strings.
Duplicate source paths are never counted as separate texts. The resulting
preference is P(favorite string)/sum(P(each distinct legal string)); it omits
any empirically estimated cipher-channel likelihood or missing-source model.
It therefore must not be labeled a posterior probability of historical truth.

Twenty scientific fixtures and 1,024 seeded small questions pass. All 2,048
model questions match exhaustive distinct-string enumeration over 6,363 source
paths. Tests cover duplicate paths, overlapping chunks, epsilon, prefix
acceptance, correlated memory, unseen contexts, EOS, exact threshold equality,
immutability, unknown abstention, state censors and edit distance.

An independent auditor works directly with **original-lattice output residuals**,
without importing the producer NFA/mass code. It checks all 1,918 complete
masses and 1,620 model abstentions, independently recomputes every edit distance
and threshold decision, and reproduces all aggregate and source-certainty
strata. The independent distance code uses a full matrix in anti-diagonal order.
Shared frozen source lattices/projection and E684's audited counts are disclosed.

Source-only masses were frozen before reference diagnostics, and all outputs
before audit. No state/phase censor occurred: the largest product graph had
66 states, below the unchanged 100,000 cap. All CPU stages took seconds, and
physical storage guards were clean. P1 exact finite mass, P2 score/mass and
singleton invariants, P3 unknown abstention pass. No model/key/source changes,
new sources/images, protected text, GPU, Azure, contact, publication or reset.

[Protocol](../experiments/E685_DISTINCT_STRING_UNCERTAINTY_PROTOCOL.md),
all diagnostics,
high-preference errors,
source-certainty strata,
[independent audit](../results/E685/v1/independent_audit.json).
