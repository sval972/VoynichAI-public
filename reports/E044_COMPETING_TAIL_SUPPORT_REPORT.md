# E044 — Competing terminal-tail support and ambiguity

Training-only descriptive audit, completed 2026-09-22. No translation, fitted predictor or new manuscript-image inspection.

## Plain-language explanation

A word ending in the transcription symbol m might be related to a word ending in r, l, or the longer sequence iin. We counted examples of all three possibilities, plus three less-supported alternatives. We required the two spellings to occur on the same physical folio, with examples inside a line and at its end. This helps us prepare comparisons of the actual handwriting; it does not tell us whether the words mean the same thing.

The r/m, l/m and iin/m possibilities all have enough examples for a small picture study. Some individual words have several observed alternatives, so there is no unique replacement rule implied by the counts. The two generator-style multi-i alternatives are sparse, and y/g has no qualifying pair in this restricted sample. Excluded or uncertain transcription material could contain further examples. Next we will freeze a small comparison set before looking at new pictures, retaining missing or unclear cases.

## Question, scope and method

Six literal relations were frozen before new counts: r/m, l/m, iin/m, iin/im, iiin/im and y/g. The latter two multi-i relations reproduce generator-table strings; iin/m and y/g were motivated by the previously reviewed linguistic preprint. Their historical status differs. Each witness contributes the same 679 eligible strict matched prose loci, analyzed separately. Witnesses are readings of the same manuscript, not independent replications. Main validation/test text was not used.

Every suffix match is retained, including excluded first tokens and empty bases. All overlapping matches remain; no longest-tail or preferred-counterpart rule is chosen. A base is a literal prefix, not a linguistic stem. Within base/physical-folio groups, a contrast requires both endpoint spellings and both interior/last positions; all four cells need not be positive. ALL_EVA keeps eligible literal matches. STA_BOUNDARY also requires an exact canonical-unit cut and identical prefix units for both hypothetical spellings; it does not establish phonetic units.

The new image-case gate requires at least five contrast groups, three bases, three physical folios, and five occurrences of each endpoint. It is a feasibility rule, not statistical power, identity evidence, or a replacement for E031's model-readiness gate.

## Complete ALL_EVA results

| Relation | Witness | Contrast groups | Bases | Folios | A / B occurrences | Largest folio share | Ready |
|---|---|---:|---:|---:|---:|---:|---|
| RM | ZL | 27 | 16 | 13 | 83 / 35 | 39.83% | True |
| RM | IT | 30 | 19 | 13 | 88 / 38 | 40.48% | True |
| LM | ZL | 23 | 10 | 15 | 79 / 32 | 30.63% | True |
| LM | IT | 24 | 11 | 16 | 89 / 33 | 28.69% | True |
| IIN_M | ZL | 27 | 14 | 11 | 113 / 35 | 29.05% | True |
| IIN_M | IT | 29 | 15 | 13 | 110 / 38 | 29.73% | True |
| IIN_IM | ZL | 2 | 2 | 2 | 17 / 2 | 73.68% | False |
| IIN_IM | IT | 2 | 2 | 2 | 17 / 2 | 73.68% | False |
| IIIN_IM | ZL | 1 | 1 | 1 | 4 / 1 | 100.00% | False |
| IIIN_IM | IT | 1 | 1 | 1 | 4 / 1 | 100.00% | False |
| YG | ZL | 0 | 0 | 0 | 0 / 0 | — | False |
| YG | IT | 0 | 0 | 0 | 0 / 0 | — | False |

A and B follow the listed relation order. The three supported families pass in both witnesses and both panels. Canonical filtering reduces r/m support from118/126 to116/122 occurrences, and iin/m from148/148 to143/143. l/m retains111/122. These are overlapping sets, so their counts must not be added as independent observations.

iin/im has only two contrast groups with17 A and2 B occurrences in each witness. iiin/im has one group with4 A and1 B. Both fail the registered gate; the strongest concentration is one folio. y/g has zero paired or contrast groups under this exact same-folio, nonfirst, nonempty-base rule. That does not establish absence of g or of relationships in excluded passages. No extra family or favorable spacing sensitivity replaces these failures.

## Ambiguity and witness disagreement

| Witness / panel | Unique eligible endpoints | No observed counterpart | One distinct counterpart | More than one |
|---|---:|---:|---:|---:|
| ZL|ALL_EVA | 4341 | 3948 | 337 | 56 |
| ZL|STA_BOUNDARY | 4286 | 3894 | 337 | 55 |
| IT|ALL_EVA | 4382 | 3974 | 352 | 56 |
| IT|STA_BOUNDARY | 4331 | 3925 | 351 | 55 |

The denominator includes unique eligible endpoint occurrences across all six families, not just m words. A supported counterpart must actually occur in the same folio. Several families can produce the same counterpart spelling; distinct-family counts are retained separately and must not be interpreted as multiple alternative words. The full proposal list includes zero-support cases. Witness-specific intersections and disagreements are saved for every paired/contrast base-folio set, without merging readings.

## Verification and operations

Independent reconstruction checked 11,779 candidate matches, 3,560 spelling fixtures, 35,720 canonical spans, 13,273 strata, 17,340 ambiguity rows and all24 configurations. All four r/m configurations reproduce E031. Seventeen scientific tests pass. All1243 prior unique hashes remain intact. CPU analysis took13.26 seconds; no GPU, Azure, download or unattended job.

The first independent verifier had a string-expression syntax error before execution. Its original is preserved at logs/setup_scripts/E044_initial_verifier_syntax_failure.py; the corrected verifier passes. No analysis output was changed or rerun to obtain a favorable result.

## Interpretation and next decision

Observation: three alternative tail relations offer contrasting handwriting cases, and multiple observed alternatives occur. Inference: an r/m-only identity claim would ignore viable competing string relations. Hypotheses: single-sign allography, multi-sign contraction, ordinary word differences and compositional/copying mechanisms remain distinct. Speculation about sound values, Hebrew or botanical names receives no new support.

This adaptive training-corpus audit establishes case availability only. A source-guided image study can check placement, boundaries and visible form, but cannot independently establish meaning. Freeze balanced pairs, an ambiguous endpoint bundle and a reverse-position comparison before new pixels. Preserve mapping failures and all prior exposure; no statistical refit.

Artifacts: [protocol](../experiments/E044_competing_tail_protocol_v1.md), [results](../results/E044/v1/results.json), [validation](../results/E044/v1/validation.json), witness agreement, [next design](../experiments/E045_design_brief.md).
