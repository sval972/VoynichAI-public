# E1491 — Productive spelling coherence beats the fixed word-identity gate

5 November2026, cycle83block6. **GLYPH_PREDICTIVE_ONLY, AUDIT_PASS.**
Frozen8637f20b577b78e9da6dee320930dc49d19c4906 before native execution.

## Plain-language explanation

**Question.** Do words on a line cohere because familiar whole words tend to
belong together, or because the same spelling tendencies extend across words,
including unfamiliar spellings?

**Approach.** Compare two shared-profile models with exactly the same probability
for an individual word and the same class prior. One recognizes internal spelling
patterns; the other uses only complete word identities learned elsewhere.
All unfamiliar words have the same class association in the latter. An
independent-word reference shares their single-word distribution.

**Finding.** The spelling-based model wins the frozen prediction criteria in
both transcriptions, overall and on unfamiliar words. Gains over word identity
are .0502/.0362 bits per word overall and .1182/.1102 on unfamiliar spellings.
All corresponding resampling ranges are positive. Word identity improves overall
prediction versus independence, so it is useful; it does not explain all the
productive model's gain.

**Why it matters.** This separates two explicit explanations at controlled word
marginals and class prevalence. The result favors this productive spelling
mechanism over this fixed lexical gate. It is narrower than identifying a
linguistic grammar, sound, language, topic or writing process.

**Limitations.** All three generators still fail their joint repetition/variant
criteria. Several groups favor the lexical rival. These are adaptively reused
TRAIN observations, related witnesses and fixed-fit resampling, not independent
confirmation. A different lexical estimator could behave differently. The winner
is predictive only, and no certified intermediate breakthrough is established.

**Next step.** Transport this exact contrast to the standing 17-group reused
validation boundary using already frozen full-TRAIN counts. Preserve the
generation failures, and do not tune the lexical smoothing or gate strength.

## Complete primary forecast contrasts

Bits per original tail word, equal physical-group weights. Ranges are 2,000
paired fixed-fit group resamples, not refitting or exposure uncertainty.

| View / stratum | GLYPH−LEXICAL | GLYPH−IID | LEXICAL−IID |
| --- | ---: | ---: | ---: |
| ZL ALL | .050220 [.013015,.085151] | .129356 [.074052,.182081] | .079135 [.042891,.117063] |
| IT ALL | .036151 [.013666,.056950] | .138957 [.094633,.183742] | .102807 [.068780,.138845] |
| ZL NOVEL | .118217 [.029469,.209394] | .098057 [.047615,.149494] | −.020160 [−.096712,.055574] |
| IT NOVEL | .110181 [.013607,.212584] | .062150 [.001014,.122189] | −.048031 [−.146253,.041268] |

GLYPH−LEXICAL has14/43 ZL and10/45 IT negative ALL groups,16/43 and21/45
negative NOVEL groups. Preserve those cases; neither uniform superiority nor
absence of lexical information follows. GLYPH−IID reproduces E1480's unchanged
whole-word means. There are17,676tail words,3,857novel words and2,257lines.

## Generative adequacy remains a failure

Rates per1,000unordered tail pairs; equal-group means, not pooled event rates.
Both literal repeats and equal-length one-sign variants must pass together.

| View | Observed repeat / variant | GLYPH mean | LEXICAL mean | IID mean |
| --- | ---: | ---: | ---: | ---: |
| ZL | 9.276 /19.655 | 6.297 /11.157 | 6.755 /11.312 | 4.757 /9.693 |
| IT | 9.843 /17.847 | 6.022 /11.272 | 6.054 /10.751 | 4.551 /9.364 |

No law passes the frozen joint envelope and practical-margin criterion. The
lexical gate does not repair the manuscript generator by remembering word
identities, despite modest overall forecast gains over IID.

## Correctness and exact closure

Finite controls independently verify component normalizers, common Q, latent
prior calibration, positive/negative identity cases, unseen gate constancy,
sequential/direct densities, A/B relabeling invariance and rejection replay.
The auditor uses rational count odds, independent gate summation/root stopping,
direct prefix products, independent local-law fits and rejection decisions.
The strict1e−10 comparison reports max9.09e−14 in native word scores. Cohort
hashes/integer records agree; all234complete cohort hashes are retained.

Producer58.04s, auditor80.32s, localCPU. Each uncompressed archive is1.66MB.
Six new derived TRAIN passes consumed and closed, with no protected/raw/image/
external source or old native phase access. All previous failures, source
examples/uncertainty and closures remain. No source grammar was reconstructed.
