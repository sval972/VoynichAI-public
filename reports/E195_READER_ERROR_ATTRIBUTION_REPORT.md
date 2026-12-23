_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E195 — Reader errors are mostly omissions; optimal letter attribution is often ambiguous

2026-10-04. Exploratory diagnosis registered after E191 aggregate endpoint scores were seen; no refitting, new decoding or new text/pixels.

## Question and exact diagnostic convention

What kinds of errors do the frozen readers make, which declared classes have support, and how often can an edit score be explained in multiple equally good ways? All2,048E191outputs are retained:1,408FITdecodes and640generated-background decodes across four arms/two decoders. Correct literal targets are used even for wrong-label controls. This is adaptive practice diagnosis, not a prospective source-recognition prediction or physical glyph reading.

A minimum edit cost often has multiple alignments. We count every minimum-cost monotone unit-Levenshtein path and attribute operations uniformly over those paths with exact rational weights. This is a declared diagnostic average, not a posterior probability of the actual writing errors. Each edge retains coordinates, labels and integer path counts. The earlier E147 marginal-operation-extrema result remains separate; mean operation values need not be actual integer operations from one alignment.

Before endpoint analysis, an independent exhaustive qualification checks all225binary-sequence pairs of lengths0–3, examining6,185complete paths. E195 also has18scientific fixtures, including40→20repeated-character binomial counts and aggregation controls. No unique alignment or physical letter ownership is forced.

## Complete FIT operation totals

All eight configurations cover the same176practice lines. The table pools codepoints across sources; these are not E191's equally weighted source means. Operation columns are expectations under the declared uniform-path convention, shown to six decimals.

| Arm | Decoder | Reference labels | Predicted labels | Edit errors | Matches | Substitutions | Deletions | Insertions | Ambiguous decodes |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| paired_coarse | greedy | 3917 | 1660 | 2780 | 1166.401175 | 464.197650 | 2286.401175 | 29.401175 | 160 |
| paired_coarse | beam32 | 3917 | 1806 | 2679 | 1263.226478 | 517.547043 | 2136.226478 | 25.226478 | 162 |
| mispaired_coarse | greedy | 3917 | 643 | 3460 | 457.678772 | 184.642455 | 3274.678772 | 0.678772 | 150 |
| mispaired_coarse | beam32 | 3917 | 983 | 3216 | 702.359483 | 279.281033 | 2935.359483 | 1.359483 | 160 |
| paired_pixel | greedy | 3917 | 2610 | 1858 | 2112.557504 | 443.884992 | 1360.557504 | 53.557504 | 137 |
| paired_pixel | beam32 | 3917 | 2680 | 1782 | 2181.174277 | 452.651445 | 1283.174277 | 46.174277 | 138 |
| mispaired_pixel | greedy | 3917 | 1023 | 3252 | 666.946624 | 354.106752 | 2895.946624 | 1.946624 | 167 |
| mispaired_pixel | beam32 | 3917 | 1290 | 3134 | 788.116660 | 496.766679 | 2632.116660 | 5.116660 | 171 |

All eight configurations have more expected deletions than substitutions or insertions. All predicted FIT totals are shorter than their references. The fixed diagnosis supports omission as the dominant computational error type, without establishing why the reader omits information. Capacity/context, the training objective, geometry and annotation policy remain alternatives.

There are1,245ambiguous FITdecodes outof1,408 (88.423295%). Generated empty-target decodes have a unique all-insertion alignment if nonempty; no additional ambiguity comes from those640cases. These are repeated decoder/model evaluations on176lines, not1,408independent manuscripts. A single chosen edit alignment would hide considerable uncertainty.

## Reference support and class error fractions

All32declared class IDs are retained, including CTC blank. Reference support is identical across every configuration; zero support gives an undefined fraction. Error percentages below are expected substitutions-out plus deletions divided by reference occurrences, so they exclude inserted characters. Full insertion counts, substituted pairs and position profiles remain in the complete rational artifact. Unicode labels are the known-script annotations, not sounds or Voynich assignments.

| Class / annotation codepoint | Reference support | Paired coarse greedy % | Paired coarse beam % | Wrong-label coarse greedy % | Wrong-label coarse beam % | Paired pixel greedy % | Paired pixel beam % | Wrong-label pixel greedy % | Wrong-label pixel beam % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 / CTC blank | 0 | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A |
| 1 / space | 731 | 31.421317 | 27.451952 | 56.298888 | 31.171844 | 12.774642 | 12.438746 | 35.042715 | 24.103106 |
| 2 / U+05D0 | 210 | 49.711790 | 49.001477 | 84.313638 | 80.031514 | 11.644569 | 10.685034 | 90.024414 | 88.828739 |
| 3 / U+05D1 | 146 | 97.945205 | 97.602740 | 100.000000 | 100.000000 | 81.506849 | 82.191781 | 98.630137 | 99.595778 |
| 4 / U+05D2 | 30 | 90.000000 | 90.000000 | 100.000000 | 100.000000 | 45.000000 | 48.333333 | 96.666667 | 96.666667 |
| 5 / U+05D3 | 86 | 100.000000 | 100.000000 | 100.000000 | 100.000000 | 94.104922 | 91.499599 | 100.000000 | 98.837209 |
| 6 / U+05D4 | 222 | 68.517201 | 65.404805 | 91.229235 | 82.933183 | 38.874213 | 39.176319 | 91.593705 | 86.910960 |
| 7 / U+05D5 | 319 | 83.861076 | 73.607504 | 93.143988 | 86.937017 | 50.138811 | 43.254822 | 81.553727 | 77.222175 |
| 8 / U+05D6 | 18 | 100.000000 | 100.000000 | 100.000000 | 100.000000 | 83.333333 | 83.333333 | 100.000000 | 100.000000 |
| 9 / U+05D7 | 96 | 98.958333 | 98.958333 | 98.958333 | 100.000000 | 82.395833 | 84.375000 | 98.958333 | 98.958333 |
| 10 / U+05D8 | 32 | 60.784314 | 67.968750 | 100.000000 | 100.000000 | 75.000000 | 75.000000 | 100.000000 | 100.000000 |
| 11 / U+05D9 | 330 | 92.129802 | 88.315290 | 97.047764 | 89.584190 | 77.796143 | 70.371901 | 93.116514 | 90.612353 |
| 12 / U+05DA | 19 | 78.947368 | 78.947368 | 100.000000 | 100.000000 | 73.684211 | 73.684211 | 100.000000 | 100.000000 |
| 13 / U+05DB | 84 | 100.000000 | 100.000000 | 97.205439 | 98.660714 | 79.047619 | 76.190476 | 98.821746 | 98.809524 |
| 14 / U+05DC | 218 | 40.466294 | 38.950999 | 94.406961 | 92.773433 | 16.765556 | 16.731153 | 88.349188 | 83.860175 |
| 15 / U+05DD | 111 | 79.279279 | 76.576577 | 100.000000 | 100.000000 | 36.936937 | 35.218940 | 92.416416 | 94.726434 |
| 16 / U+05DE | 191 | 75.506607 | 70.924956 | 97.382199 | 99.476440 | 55.674937 | 54.706351 | 96.496061 | 98.315868 |
| 17 / U+05DF | 55 | 89.090909 | 89.090909 | 100.000000 | 100.000000 | 76.363636 | 76.363636 | 97.961433 | 98.158657 |
| 18 / U+05E0 | 85 | 88.470588 | 89.852941 | 90.496535 | 91.260504 | 61.008403 | 60.000000 | 97.857680 | 99.411765 |
| 19 / U+05E1 | 37 | 100.000000 | 100.000000 | 99.034749 | 99.034749 | 89.189189 | 89.189189 | 100.000000 | 100.000000 |
| 20 / U+05E2 | 143 | 67.343165 | 68.549277 | 97.105062 | 99.300699 | 33.636364 | 32.817183 | 99.300699 | 99.300699 |
| 21 / U+05E3 | 6 | 100.000000 | 100.000000 | 100.000000 | 100.000000 | 50.000000 | 50.000000 | 100.000000 | 100.000000 |
| 22 / U+05E4 | 47 | 95.744681 | 95.744681 | 100.000000 | 100.000000 | 58.181358 | 57.269504 | 97.872340 | 97.872340 |
| 23 / U+05E5 | 14 | 100.000000 | 100.000000 | 100.000000 | 100.000000 | 42.857143 | 42.857143 | 100.000000 | 100.000000 |
| 24 / U+05E6 | 36 | 100.000000 | 100.000000 | 97.222222 | 97.222222 | 55.900086 | 55.810983 | 100.000000 | 97.222222 |
| 25 / U+05E7 | 52 | 92.307692 | 90.384615 | 100.000000 | 100.000000 | 47.210482 | 45.173993 | 99.306238 | 99.421062 |
| 26 / U+05E8 | 191 | 100.000000 | 99.476440 | 90.008888 | 92.305867 | 74.250357 | 72.862062 | 94.203949 | 92.141560 |
| 27 / U+05E9 | 180 | 56.467732 | 54.963263 | 100.000000 | 99.444444 | 38.697856 | 33.750000 | 99.444444 | 99.097222 |
| 28 / U+05EA | 142 | 77.347263 | 77.172818 | 100.000000 | 100.000000 | 68.905097 | 67.723005 | 100.000000 | 100.000000 |
| 29 / U+FB4F | 0 | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A |
| 30 / U+0027 | 3 | 0.000000 | 6.666667 | 100.000000 | 100.000000 | 33.333333 | 33.333333 | 100.000000 | 100.000000 |
| 31 / U+003A | 83 | 91.566265 | 92.771084 | 98.795181 | 100.000000 | 25.929806 | 29.544264 | 90.280904 | 91.736367 |

Class/position attributions depend on all optimal sequence alignments and documentary target units. They cannot establish that a particular drawn letter is missing, substituted or a final form. A rare class or a high mean error is not a diagnosis of mislabeled images. CTC blank is a path state, whereas the space annotation is a sequence class; an output gap and no-writing background are not the same labelled event.

## Verification and remaining limits


A correct diagnostic does not make the reader ready: E191source-fit/background-refusal/joint predicates still FAIL. This does not diagnose causal contributions of learning rate, context or physical label policy. Do not tune a threshold or report uniform-path averages as measured physical glyph frequencies.

## Plain-language explanation

**Question.** What is the reader getting wrong, and can we tell exactly which letter caused each error?

**Approach.** We used every saved prediction. Instead of choosing one convenient edit explanation, we counted every equally good explanation and kept their uncertainty. We checked the calculation on small cases by listing all possibilities.

**Findings.** Omissions dominate all eight reader/decoder combinations: the programs usually produce too few characters. Most practice decodes also have several equally good edit explanations, so assigning each error to one particular letter would give false precision. The full tables retain common and rare characters as well as the wrong-label controls.

**Limits.** An averaged edit explanation does not show what happened to the ink on the page. Omissions could reflect image context, model capacity, training priorities or annotation differences. These are known-script practice images, not Voynich translations.

**Next step.** Form a bounded, testable reader-design hypothesis before another long run. A useful candidate is broader horizontal image context with the same parameter budget, qualified on generated images before historical practice. Continue source/mechanism/anchor research separately and keep unseen data closed until its own frozen evaluation.

[Protocol](../experiments/E195_reader_error_attribution_protocol_v1.md), exact profiles, [validation](../results/E195/v1/validation.json), small-grid qualification, [fixed reader results](E191_HISTORICAL_PIXEL_FIT_REPORT.md), [earlier marginal diagnosis](E147_PATH_DIAGNOSIS_REPORT.md).
