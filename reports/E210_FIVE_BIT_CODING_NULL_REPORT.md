_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E210 — Bit coding can change fluctuation amplitude without long-range covariance

2026-10-04. Registered exact known-answer null controls; no manuscript or natural-language sample.

## Finding

All six predictions pass. The same independent, equally likely two-letter source yields above-reference fluctuations when coded00000/11111 and below-reference fluctuations when coded00101/11010. In both encodings, every covariance after four bit positions is exactly zero. Their long-scale root-variance exponent remains1/2; the encoding changes its amplitude. A32-letter source uniformly using all32five-bit words produces the ordinary independent-bit reference exactly.

Therefore F(l)>sqrt(l), by itself, is not sufficient evidence of LONG-range covariance or linguistic memory. Short correlations introduced inside one codeword can increase the variance at arbitrarily large window sizes. This counterexample tests the sufficiency of that diagnostic, not the actual manuscript's memory or a complete published analysis.

## Exact result

A uniformly random start phase0..4 makes the coded process stationary. Every bit-position mean is zero. Different source-letter draws are independent; only pairs within one five-bit codeword contribute covariance. With C(h) denoting bit covariance,

F²(l) = l*C(0) + 2*sum_(h=1..l-1) (l-h)*C(h).

All three codebooks have C(0)=1 and C(h)=0 for h>=5. For l>=5 their exact variances are5l-8, (l+8)/5, andl, respectively. Thus F(l) approaches sqrt(5l), sqrt(l/5), or sqrt(l). All have exponent1/2. Zero distant covariance does not assert that every possible higher-order property of an encoded stream is independent.

| Bit-window length | F²:00000/11111 | F²:00101/11010 | F²:all32codes | Independent-bit reference l |
|---|---:|---:|---:|---:|
| 5 | 17 | 13/5 | 5 | 5 |
| 25 | 117 | 33/5 | 25 | 25 |
| 100 | 492 | 108/5 | 100 | 100 |
| 1000 | 4992 | 1008/5 | 1000 | 1000 |

At l100, variance492 exceeds reference100, while the alternate encoding gives108/5=21.6. These are exact population statements, not outcomes selected from noisy samples.


The plotted curves use all3,000 exact variance values; the covariance panel shows where dependence ends. Above-reference amplitude alone is distinct from a higher asymptotic exponent or a slowly decaying covariance tail. A short fitting range can also be affected by the finite codeword scale; that separate estimation question was not tested here.

## Independent verification

All12 scientific fixtures,30 short-window cases/16,436 complete source-block paths,123 covariance values,3,000 long-window variance values,ten regenerated source arrays and105 exact-integer simulation cells agree. The short oracle enumerates every block choice and start phase using Fraction weights. A separate per-bit joint enumeration supplies covariance, and separate long formulas supply every long variance. Descriptive simulations use five fixed seeds,50,000 independent letters each. The first two encodings use byte-identical letter IDs. An independent direct convolution checks every simulation sum, squared sum, centered variance and bit/source hash.

Simulated windows overlap and are not independent trials. No pvalues, confidence intervals, fitted thresholds or empirical tolerances were selected. The exact counterexample does not rely on simulation. The figure's numerical inputs were checked and its layout visually inspected.

## Source interpretation and next gate

LR009 identified the amplitude criterion in the original supplementary S4 methods, PDF43–44. The main paper download remains unavailable; no claim is made that its full interpretation rests only on this criterion. Its original coding assignments and actual source text were not acquired or analyzed here. This result does not show that the manuscript lacks long-range structure, exclude any cipher/language, or explain its contents.

A useful future memory analysis must use a code-specific null, distinguish short codeword-scale dependence from slow decay, and check scaling-range/assignment sensitivity before an unfamiliar-text interpretation. Register those known-answer estimation controls separately before any corpus comparison. Existing native roles and closed hypotheses remain unchanged. Both CPU storage guards finish without new events; E209 GPUpractice comparison remains separately active. No Azure/reset/publication/contact.

## Plain-language explanation

**Question.** Can a way of writing independent random letters make them look as if they have long memory?

**Approach.** We gave each random letter a five-bit code and calculated exactly how much the running bit sum fluctuates. We used two different codes for the same letter sequence and checked the result by listing every short possibility.

**Findings.** Yes: one coding produces much larger fluctuations and another much smaller fluctuations, despite identical independent letters. All correlations in these examples stop within the five-bit block. The larger fluctuation alone cannot prove long-range memory in the original letters.

**Limits.** We have tested a diagnostic on artificial examples, not measured or translated the Voynich manuscript. Genuine long-range structure would require additional evidence.

**Next step.** Check how coding choices and the selected measurement scale affect memory estimates, using known answers first. Keep the matched image-reader experiment and context-assisted decoding research separate.

[Protocol](../experiments/E210_five_bit_null_protocol_v1.md), all exact controls, complete enumeration, all simulation cells, [independent validation](../results/E210/v1/validation.json), [original supplementary source review](LR009_NAIBBE_SUPPLEMENTARY_METHODS_REPORT.md).
