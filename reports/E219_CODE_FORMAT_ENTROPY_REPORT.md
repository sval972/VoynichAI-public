_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E219 — Code format can impose positional predictability

2026-10-04. Exact source-free mathematical control; all six registered gates pass. No manuscript entropy measurement or reproduction of an inaccessible paper estimator.

## Known process and definitions

An IID binary plaintext with probability p of A is encoded as A→qroa and B→qrob. Every four-glyph code word has the same three-glyph prefix and a variable ending. Compare literal words with all 24 equally likely internal permutations of each word. Nine fixed rational probabilities include constant-source endpoints. Every one of the 120 bijections of the five glyph names is checked.

Entropy is calculated from exact rational category weights as rational coefficients of log2(primes). Unique prime factorization gives exact signatures; floats are only descriptive display values. Conditional entropy groups joint context/next-glyph weights. Both within-word context orders score the SAME target positions 3 and 4. A separate intentionally unmatched comparison uses bigram positions 2–4 and trigram 3–4. Original whole-stream calculations include boundaries between independent successive words.

## Exact results

Let H be the binary plaintext entropy. For coded words, positional entropy is [0,0,0,H], marginal glyph entropy 2+H/4, and matched within-word bigram/trigram entropy H/2 each. The additional context gain is zero. Original whole-stream entropy for both context orders is H/4 per glyph: four glyphs carry one plaintext letter's information, despite a larger marginal glyph entropy.

After uniform within-word permutation, all four position entropies become 2+H/4. On common target positions, bigram entropy is log2(3)+H/4 and trigram entropy 1+H/4; their difference is log2(3/2). The shuffled format can add randomness even when the source is constant. It therefore cannot be read as an estimate of original plaintext information or meaning.

At p=1/2:

| Measure, bits per specified scored glyph | Fixed code | Internal shuffle |
|---|---:|---:|
| Positional entropy, positions 1–4 | 0, 0, 0, 1 | 2.25, 2.25, 2.25, 2.25 |
| Common-position bigram | 0.5 | 1.834963 |
| Common-position trigram | 0.5 | 1.25 |
| Common-position gain | 0 | 0.584963 |


The code's middle is predictable because of its format, even though original letters are independent. The two ending glyphs occur only at word ends by construction. Renaming every glyph leaves every entropy signature unchanged, so these statistics cannot identify letter meanings or a language.

The intentionally unmatched coded cohorts give H/3 versus H/2, a difference −H/6. At p=1/2 that is 1/3 minus 1/2 = −1/6. This is not a violation of the conditioning theorem: its target distributions differ. It is a concrete reason to preserve scoring positions and denominators when comparing context orders. We do not assert that the LR013 paper used unmatched cohorts.

## Verification and interpretation limits

All 18 base cases match both independent closed forms and directly enumerated weighted word/context probabilities. All 2,160 renamed cases match their exact unchanged signatures. All 18 scientific fixtures pass. A separate verifier uses SymPy prime factorization and its own probability/count construction; it shares neither production entropy code nor word generator. Both storage guards finish without events.

The PNG/SVG displays use 12 audited numeric values. The first figure's legend overlap is preserved; a separate layout-only v2 passes visual inspection without clipping or overlap. No probabilities, cases or results were changed.

This is a known-code counterexample to interpreting predictable middle positions or small extra context gain as a key/translation by themselves. It does not identify Voynich's actual production, refute the unexamined LR013 estimates, or equate our toy vocabulary with natural-language words. E210's separate fluctuation null remains distinct. No native/source/CAL/FINAL/SeedLing text, GPU, Azure/reset/publication/contact.

## Next step

Retain code-format and label-invariance controls in any later structural comparison. Obtain exact definitions before a paper replication; use identical target cohorts, length/representation controls and source-specific nulls. Continue the independent hidden-key source benchmark before applying a reading model to native text.

## Plain-language explanation

**Question.** Could a code make its middle characters easy to predict even when the original letters are random?

**Approach.** We made two code words with the same prefix, calculated every probability exactly, and checked every renaming of the glyphs.

**Findings.** The middle becomes completely predictable. Scrambling the inside of the code words destroys that pattern, and changing the glyph names does not reveal what they mean. Characters restricted to endings can also arise from code design, so that observation alone does not settle a language.

**Limits.** This is a toy example, not a measurement of Voynich. It does not show that Voynich used this code or that a recent paper made a calculation error.

**Next step.** Use these controls when judging statistical similarities, while testing actual recovery separately on known messages.

[Protocol](../experiments/E219_exact_code_format_entropy_protocol_v1.md), all exact base cases, [audit](../results/E219/v1/validation.json), SVG figure.
