# E213 — Plaintext length and visible ciphertext tokens

2026-10-04. Exact source-free accounting; all six registered predicates pass. No manuscript calculation or decipherment.

## Model and verification

The stated ideal model chooses one-letter chunks with probability17/36 and two-letter chunks otherwise, with a forced final single letter. Each ordinary ciphertext boundary is omitted with probability3/100. Remaining visible tokens may therefore contain several components.

All66 exact distributions for plaintext lengths0–32 agree with an independent combinatorial formula. Direct enumeration checks2,019 composition/boundary-mask paths. The two original implementations' respacing/space-removal functions agree on decision support through8,076 unchanged-function calls and40,206 queued draws. Twelve fixtures and four longer64/120/256/512-letter moment/single-token checks pass.

The source support check uses literal placeholder tokens, without executing card selection or encryption bodies. It verifies spacing behavior, not cipher glyph likelihood. Exact probabilities refer to independent ideal uniform draws; they do not claim the exact finite-precision Python PRNG seed-ensemble law.

## Findings

With all ciphertext separators preserved, a token cannot encode three or more plaintext letters under this one/two-letter model. With3% separator loss, a single visible token can contain any finite tested plaintext length, with a strictly positive, potentially extremely small probability.

For a four-letter isolated plaintext, the probability of a single visible token is exactly **46,209,439/5,184,000,000**, approximately **0.891386%**. This accounts for every permitted chunking and required omitted boundary, rather than treating3% as a fixed cap.

For120 plaintext letters, expected ordinary tokens are approximately78.771570 and expected visible tokens76.438423. These are conditional model expectations, not observed manuscript counts or a ratio of expectations interpreted as a semantic quantity. Space loss reduces the expected visible count for every tested nontrivial length.

## What it does and does not constrain

A visible token is not necessarily a whole natural-language word or a single ordinary component. The nominal omission probability does not impose a deterministic maximum joined length. These distinctions matter when interpreting a picture label, but do not identify the label's language, function, historical spelling or meaning.

The four-letter calculation does not assess the juniper identification or map Voynich signs to Hebrew sounds. A true name might be abbreviated, distributed across tokens, referenced by an index or encoded under another mechanism. Independent physical/semantic evidence is still needed. An event being possible does not make it plausible for an entire label system; repeated-label predictions would require separately qualified observations and registration.

Next, finish the independently audited known-message context study and review whether its scores select correct answers rather than merely plausible language. Any manuscript label-density test requires independent annotation and explicit token/spacing uncertainty. No native/CAL/FINAL data, Azure, reset, contact or publication was used.

## Plain-language explanation

**Question.** Does one visible cipher word necessarily contain only one or two letters of the original message?

**Approach.** We calculated every way short artificial messages could be split and have spaces removed, then checked the arithmetic and the original spacing functions independently.

**Findings.** With all spaces preserved, yes under this model. If spaces are occasionally removed, several chunks can join. A four-letter message becomes one visible token about0.89% of the time in the stated model.

**Limits.** This does not tell us what an actual manuscript label says or whether the proposed cipher was historically used.

**Next step.** Test reliable known-message recovery, then require independent evidence before interpreting illustration labels as complete names.

[Protocol](../experiments/E213_respacing_accounting_protocol_v1.md), [exact results](../results/E213/v1/summary.json), [independent qualification](../results/E213/v1/validation.json). Original functions: Michael A. Greshko2025, [Naibbe article](https://www.tandfonline.com/doi/full/10.1080/01611194.2025.2566408), pinned sources preserved under LR007.
