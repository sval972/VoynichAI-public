_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E015: matched short-window benchmark and a reference sensitivity

Completed 2026-09-19. [Frozen protocol](../experiments/E015_windows_protocol_v1.md); results; independent verification.

## Plain-language explanation

We compared equally sized collections of four-word passages from the Voynich training text and the historical abbreviation control. We used the same number of words and neighboring word pairs, and repeated the comparison with several reversible ways of counting written units.

Voynich's next written unit remains more predictable inside words across every tested comparison. Its neighboring-edge score is also consistently higher **relative to this particular scrambled reference**. Repeated-word frequency does not give the same consistent separation.

The qualification about the reference matters. In these small samples, the historical text actually has higher **raw** edge scores. Its scrambled versions score higher still, leaving a negative difference. That is not negative information; it is a difference between two measurements. The direction of the historical expansion effect on that difference also changes from our earlier full-run analysis. We therefore have not shown that Voynich has intrinsically stronger word-to-word links under every reasonable measure.

The comparison passed complete independent replay and all **127 tests**. It strengthens the evidence for a particular joint statistical mismatch under fixed measurements, while exposing a reference choice we must understand. Next we will keep every sampled word and original pair fixed and change only how broadly the reference can shuffle endpoints. No language, cipher or translation has been identified.

## Fixed design and what is matched


Each source locus or conservative historical run is partitioned into disjoint four-word blocks from its beginning. Unused tails are retained in the inventory. Blocks never cross actual source segments; the reference later shuffles endpoints within each selected block. For each family we draw 32 samples without replacement within a sample at each of two budgets: **128 windows / 512 words / 384 boundaries**, and **256 windows / 1,024 words / 768 boundaries**. Windows can recur across samples. Paired levels/units use identical source occurrences; cross-source samples match nominal counts, not linguistic content.

| Family | Candidate windows | Source groups with windows | Unused tail words |
|---|---:|---:|---:|
| ZL strict | 1,165 | 43 folios | 1,022 |
| ZL split | 2,308 | 45 folios | 1,812 |
| ZL join | 2,101 | 45 folios | 1,833 |
| IT, each identical policy | 2,975 | 45 folios | 2,351 |
| Historical paired control | 10,472 | 123 page occurrences | 17,270 |

All families pass the prospective 256-window/10-source-group gate. Native folios and historical page-event occurrences are different grouping units. Historical runs include conservative punctuation/editorial barriers; native eligibility differs. Starting blocks at each segment's first word weights positions and longer segments differently. Alphabets, total written units, genre, true spacing/glyph identity, uncertainty selection and independent information remain unmatched. This is a bounded benchmark, not a causal cross-manuscript comparison.

## Larger registered budget: 1,024 words per sample

Values are means over the 32 fixed samples. Within-word uncertainty is conditional entropy using the actual within-pair predecessor marginal, in bits per adjacent unit pair. Edge quantities are bits per boundary. The saved key `corrected_mi_bits` means **raw MI minus mean reference MI**, not an unbiased or intrinsically nonnegative information estimate.

| Source / unit | Within-word uncertainty | Raw edge MI | Raw minus reference | Distinct fraction |
|---|---:|---:|---:|---:|
| ZL strict / EVA | 1.933325 | 0.268405 | 0.144014 | 0.543335 |
| ZL strict / STA | 2.260338 | 0.340452 | 0.148343 | 0.543335 |
| ZL split / EVA | 1.935580 | 0.309347 | 0.165407 | 0.527832 |
| ZL split / STA | 2.264292 | 0.377759 | 0.161828 | 0.527832 |
| ZL join / EVA | 1.958358 | 0.279591 | 0.148389 | 0.567139 |
| ZL join / STA | 2.288898 | 0.345865 | 0.144052 | 0.567139 |
| IT all policies / EVA | 1.986880 | 0.288318 | 0.150201 | 0.548370 |
| IT all policies / STA | 2.318909 | 0.364601 | 0.148438 | 0.548370 |
| CW abbreviated / codepoints | 3.333266 | 0.695758 | -0.033405 | 0.580811 |
| CW abbreviated / mark groups | 3.352857 | 1.259591 | -0.063495 | 0.580811 |
| CW expanded / codepoints | 3.132476 | 0.487290 | -0.024603 | 0.568970 |
| CW expanded / mark groups | 3.132544 | 0.487290 | -0.024603 | 0.568970 |


Every sample and all 100 references per sample remain saved through counts, canonical table hashes and exact replay inputs. The figure shows conditional sample percentiles, not confidence intervals. The repeated IT policies are collapsed only visually; their complete outputs remain.

## Smaller registered budget: 512 words per sample

| Source / unit | Within-word uncertainty | Raw minus reference | Distinct fraction |
|---|---:|---:|---:|
| ZL strict / EVA | 1.892596 | 0.136256 | 0.635620 |
| ZL strict / STA | 2.193070 | 0.135001 | 0.635620 |
| ZL split / EVA | 1.913702 | 0.162165 | 0.631287 |
| ZL split / STA | 2.221679 | 0.155546 | 0.631287 |
| ZL join / EVA | 1.929549 | 0.135643 | 0.662903 |
| ZL join / STA | 2.238616 | 0.133242 | 0.662903 |
| IT all policies / EVA | 1.968420 | 0.140951 | 0.646301 |
| IT all policies / STA | 2.276973 | 0.129052 | 0.646301 |
| CW abbreviated / codepoints | 3.191507 | -0.023654 | 0.645203 |
| CW abbreviated / mark groups | 3.191527 | -0.043064 | 0.645203 |
| CW expanded / codepoints | 3.022581 | -0.015921 | 0.633362 |
| CW expanded / mark groups | 3.022653 | -0.015921 | 0.633362 |


Absolute numbers depend on sample size and unit choice, but the registered cross-source directions for within-word uncertainty and this reference contrast persist. At both budgets, whole-token identity and distinct fraction are exactly invariant under reversible unit conversion, as required.

## All cross-source contrasts and paired changes

There are **96 source/unit/budget comparison groups**, each containing 32 indexed sample differences: **3,072 rows**. These are correlated views and reused source material, not 96 independent studies. Every native-minus-historical within-word uncertainty difference is negative in every retained sample; group means range **-1.419532 to -0.745608 bits/pair**. Every native-minus-historical edge reference contrast is positive in every sample; mean differences range **+0.144972 to +0.228902 bits/boundary**. No p-values, multiplicity inference or family-wide rejection.

Distinct-word fraction is less diagnostic here: mean native-minus-historical differences range **-0.052979 to +0.029541**, changing sign across comparisons. Only four comparison groups retain a strictly negative difference in every sampled draw, with none uniformly positive. Repetition does not share the uniform ordering of the other two registered endpoints.

All **640** paired unit/expansion rows are retained. At the larger budget, historical expansion lowers raw MI from 0.695758 to 0.487290 for codepoints, but raises raw-minus-reference from -0.033405 to -0.024603. At mark-group level, it raises that difference from -0.063495 to -0.024603. Grouping marks leaves token identity fixed but changes endpoint alphabets and the reference behavior. Expanded M/C edge scores coincide in the sampled records; this is an observed sensitivity control, not proof that all expanded-source marks are irrelevant.

## Why the reference needs further study

E013's full conservative-run analysis gave codepoint reference contrasts +0.014304 abbreviated and +0.007903 expanded, an expansion change of -0.006401. E015's selected small windows give negative means and a positive expansion change. Both computations independently reconstruct. The sample, grouping and reference scope changed together, so this is not a contradiction between measurements of an identical estimand and cannot be assigned to one cause yet.

The historical small-sample raw MI values are larger than the native values; their much larger reference means reverse the comparative ordering after subtraction. Different alphabets and sparse pair tables affect plugin MI, and local shuffles preserve local marginals while breaking some order/length constraints. Subtracting their mean is a specified reference contrast, not a general solution to every finite-sample or source confound. A negative contrast means only that the observed raw score is below its own reference average.

The current result supports a bounded H007 measurement/reference sensitivity and an explicit structural benchmark. It does not show that all natural languages or abbreviation systems fail, or that Voynich has universally greater dependence. The historical source remains one selected scholarly edition, with all E012–E014 source/unit qualifications. No additional model flexibility is justified solely by this contrast.

## Verification and next decision

An independent implementation reconstructs all candidate pools, support gates, sample indices, historical mark grouping and E008 reference STA conversion. It replays every sufficient count, uses alternative entropy identities, and reconstructs every per-window shuffle with indexed Fisher–Yates. **1,024 sample analyses**, **103,424 raw/reference tables**, **640 paired rows** and **3,072 cross-source rows** pass; all **127 tests**, reversible-token invariance, IT policy identity and earlier artifact hashes pass.

Numerical run: **138.71 seconds**, local CPU; about **29.1 MB** including the inspected figure. No protocol deviation, new download/package, GPU, Azure, main-holdout computation or external publication. Complete report/verification artifacts are preserved before the next study.

Next: [E016 reference-conditioning design](../experiments/E016_design_brief.md). Hold E015's observed words, units, windows and pairs fixed; compare within-window, original-segment, source-group and pooled reference scopes. This isolates one sensitivity before choosing a stronger interpretation or a predictive follow-up.
