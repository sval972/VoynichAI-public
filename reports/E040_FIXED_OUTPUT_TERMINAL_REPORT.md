_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E040 — Terminal layout in the unchanged generator texts

2026-09-22. Complete fixed-output descriptive study. No new generation, model training or native corpus calculation.

## Plain-language explanation

**Question.** The published copying program contains a rule that changes certain endings when a proposed word reaches the remaining line space. Does its finished text actually show a preference for m at the ends of lines?

**Approach.** We counted every word in the two saved texts from our earlier reproducibility study: 21,291 words in total. We distinguished the actual last word of each line from all earlier words and checked that excluding short lines or one-letter words did not reverse the result. These are invented texts produced by a program, not two manuscript samples.

**Finding.** The predicted preference appears in both texts. Among words ending in either r or m, around 72% of line-final words end in m, compared with 10–12% of words elsewhere in a line. However, many m-ending words still appear before the end of a line. Strong preference is different from an absolute rule.

**Why this matters.** A program with no language decoder can produce this broad positional pattern. The Voynich pattern therefore does not, by itself, identify Hebrew final letters, prove that r and m are the same letter, or establish that the manuscript was created by copying. This program was deliberately informed by Voynich, so the resemblance is partly built into its design.

**Limitations and next step.** These two outputs cannot tell us how all runs behave, whether the detailed pattern matches the manuscript, or which program step produced each m-ending word. Next, a tightly controlled observation-only replay could follow the ending-change step through acceptance and final output, while requiring exactly the same text as before. No such replay has started.

## Frozen design and preserved material

[Protocol](../experiments/E040_fixed_terminal_protocol_v1.md), [registration](../data/metadata/E040_preregistration.json), exact results, complete word ledger.

Exactly the E026 restricted primary-build outputs with seeds 19 and 55 were used, each containing 1,199 generated lines after removal of the original source line. Their previously sealed hashes were checked. The initial source was externally selected in the upstream configuration; exclusion from this count does not remove its influence on generation. E026's disclosed adaptations still apply. No extra seeds, new text generation, parameter tuning or historical-source acquisition occurred.

A word is an original whitespace-delimited spelling. Endings are literal final ASCII characters, not the generator's internal glyph tokens or a newly established manuscript alphabet. Every row preserves seed, original line and word indices, line word count, spelling and position. Filtering never reassigns the physical last word. All counts below describe these fixed artifacts; no p-values, confidence intervals, pooled seed estimates or independent-folio claims are used.

## Primary result

Eligible lines have at least three words. The effect compares **m share within the r/m-ending pair**, not m as a percentage of all words. The prediction, frozen after the source audit but before these counts, was a positive difference in each seed. Both meet it with nonempty denominators.

| Seed | Eligible lines | Last-word m / (m+r) | Nonlast-word m / (m+r) | Difference |
|---|---:|---:|---:|---:|
| 19 | 1,188 | 379/522 (72.61%) | 327/2715 (12.04%) | 60.56 pp |
| 55 | 1,191 | 439/611 (71.85%) | 323/3118 (10.36%) | 61.49 pp |

For seed 19, the eligible text has 1,188 last words and 9,613 nonlast words: 379 and 327 end in m, respectively. For seed 55, the corresponding totals are 1,191 and 9,261, with 439 and 323 m endings. Consequently, m's share of **all words at that position** is approximately 31.90% versus 3.40% in seed 19 and 36.86% versus 3.49% in seed 55. These denominators answer a different question from the table's within-pair comparison.

Exceptions are substantial: 327/706 (46.32%) of seed 19's m-ending words and 323/762 (42.39%) of seed 55's occur in nonlast position. There are many more nonlast opportunities, so these observations coexist with a strong line-final preference. The fixed program outputs do not obey a perfect-final m convention.

## Registered sensitivities and accounting

| Panel | Eligibility | Seed 19 last-minus-nonlast m share | Seed 55 last-minus-nonlast m share |
|---|---|---:|---:|
| A, primary | Lines >=3 words; all words | 60.56 pp | 61.49 pp |
| B | Same lines; word length >=2 | 60.56 pp | 61.49 pp |
| C | All nonempty lines; all words | 60.45 pp | 61.47 pp |
| D | All nonempty lines; word length >=2 | 60.45 pp | 61.47 pp |

Seed 19 retains 10,801/10,823 words under primary eligibility; its eleven excluded lines each contain two words. Seed 55 retains 10,452/10,468 words, excluding eight two-word lines. No lines have fewer than two words. Every excluded word remains in the ledger. The full final-character tables, position-specific word denominators, ending rates and nonlast fractions are retained for all eight seed/panel combinations. Excluding one-letter words changes some all-word denominators but none of the observed r/m-pair counts; that is a result, not a rule assumed in advance.

## What follows, and what does not

**Observation:** the already generated artifacts exhibit the source-informed directional prediction, robust to the registered eligibility changes. **Inference:** a generator that copies and changes spellings with explicit line-layout conventions can exhibit this broad feature without decoding a language. **Unresolved hypothesis:** whether such a mechanism explains any particular part of the manuscript's formation.

E030–E037 already established and investigated a training-corpus m/r positional contrast. This study makes no new native numerical comparison and no claim that effect sizes match. Native transcription uncertainty, eligibility, same-base/folio controls and the program's single-sequence structure differ. The two development outputs are not independent samples of manuscript writing, and previous adaptive study of these outputs limits confirmatory interpretation.

The source audit shows a candidate mechanism; the final strings show a pattern. They do not connect each final word to a particular source proposal or rule. Accepted changes, rejected candidates, further shortening, subsequent copying and continued writing may all matter. Even a perfectly faithful observation trace would establish pathway attribution in this implementation, not the causal effect of disabling the rule or the historical manuscript mechanism.

H004 receives a demonstrated broad structural capability of this specific implementation, not manuscript identification. H009 common-letter identity remains unresolved; H010 botanical and H011 Hebrew-encoding claims receive no new support. E038 historical-control gaps remain unresolved. E029's prefix-lineage study remains separate and deferred.


[Independent verification](../results/E040/v1/validation.json) reconstructs every one of 21,291 word rows from E026's original all_lines files after removing the first line, and checks all eight panels and 168 ending-count cells, exact rational contrasts, denominators and fractions. Six scientific tests pass, covering line boundaries, filtering without moving boundaries, short-line eligibility, empty denominators, negative/zero contrasts and refusal of silent normalization. All 775 prior unique artifact hashes are intact. No failed numerical result was omitted; this run required no correction.

All artifacts remain inside VoynichAI. No main holdout use, GPU, Azure resource, external publication or background job. Next: [E041 observation-only terminal lineage design](../experiments/E041_design_brief.md). Stop at a verified checkpoint near the user's requested remaining-allowance threshold before starting that more involved replay.
