_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E008: exact unit conversion and length-pattern sensitivity

Internal research report, 2026-09-19. Training-only development study. Frozen method, unchanged passages and boundaries; no model fitting.

## Plain-language explanation

We checked whether a pattern depends on what the computer counts as one character. A modern transcription sometimes uses several typed letters for a larger documented sign group. We converted the already-selected passages into STA, a notation that represents such groups explicitly, and checked that every converted token recovers its original spelling exactly.

The original conversion program and our implementation agree on every checked input. This gives us a trustworthy way to change the counting units while preserving the text. It does **not** prove that STA's groups were the manuscript writer's letters.

**The beginning-token pattern survives this change; the ending-token pattern is sensitive to it.** In the ZL view where uncertain gaps are joined, the average last-token contrast changes from −0.135 EVA characters to +0.164 STA units. In plain terms, the last token goes from shorter than the interior average to longer, on exactly the same passages and token boundaries. Under strict spacing it remains shorter, but the contrast is much smaller: −0.391 becomes −0.073.

This limits how we can describe the manuscript. Saying “the last word is shorter” hides assumptions about both the spaces and the units. We can instead report the precise pattern under each documented representation. No meanings or translation follow from it.

Next we will design a fair prediction comparison: both character and unit models must assign probabilities to the **same typed strings**, accounting for every unit sequence that could produce them. Simply comparing bits per character with bits per larger unit would answer a different question.

## Protocol and conversion scope

The [prospective protocol](../experiments/E008_units_protocol_v1.md) fixed the mapping, correctness gates and two length endpoints before corpus conversion. ZL declares `Eva-`; IT declares `EvaT`. We used each source's own table to the same detailed STA1 target, with no family coarsening or regularisation. The source/rights and prior-art review is [recorded separately](../literature/notes/E008_source_audit.md), with pinned documentary hashes.

The [maintainer's STA documentation](https://www.voynich.nu/extra/sta.html) distinguishes detailed encoding from lossy simplification and cautions that its groups need not be single historical characters. The actual [mapping tables](https://www.voynich.nu/software/bitrans/) contain 242 ZL-compatible and 59 Takahashi-compatible rules; our lowercase-token subset uses 45 and 55 respectively. Uncertainty, ligature markup, extension codes and other excluded input are not silently stripped by the converter. All existing E003 exclusion decisions remain intact.

The [bitrans manual](https://www.voynich.nu/software/bitrans/Bitrans_manual.pdf) and inspected source specify non-cascading replacements prioritized by input length, with table order breaking ties. Our implementation preserves that global rule order rather than substituting a leftmost-prefix algorithm. Output codes are treated as two-byte atomic identifiers, not two characters. Spans identify offsets in the policy-normalized input token; they are not raw IVTFF byte offsets or image coordinates.

## Correctness and coverage

The unmodified bitrans 1.5 source was compiled with the installed MSVC toolchain. It agrees exactly with our conversion for 6,461 ZL-table and 6,468 IT-table synthetic strings, plus all 3,455 and 3,744 unique eligible manuscript tokens respectively. Synthetic cases include every scoped rule, overlapping sequences, exhaustive `einr` strings through length six and fixed-seed random inputs. Every accepted token has complete contiguous source spans and decodes back exactly. There are no conversion exclusions or mismatches beyond the pre-existing locus eligibility rules.

The compiler reports an upstream missing-return warning in `ReadRules`. We preserved it and the unmodified source; successful behavior on this compiler is not a portability guarantee. An independent interval-packing verifier reconstructs all saved reference outputs and token spans, so the result does not rely solely on the C executable. No upstream patch or source publication occurred.

| View | Loci | Tokens | EVA codepoints | STA units | Tokens with changed length |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL|strict-v1 | 682 | 5,682 | 29,673 | 24,024 | 69.1% |
| ZL|uncertain-split-v1 | 1,216 | 11,044 | 55,277 | 44,739 | 66.4% |
| ZL|uncertain-join-v1 | 1,211 | 10,237 | 55,199 | 44,684 | 70.0% |
| IT|strict-v1 | 1,575 | 14,251 | 72,532 | 58,790 | 67.2% |

The two other IT policies are identical and retained in the results. Output units are about 81% of input codepoints in each view. That reduction is a representation property, not a compression or language-discovery claim. Across the six correlated views, 69,716 token occurrences and 7,834 locus records were reconstructed; these totals are not independent samples or unique manuscript coverage.

## Registered length comparison

Each contrast is the first or last token's length minus the mean length of that same locus's interior tokens. EVA and STA use the same tokens. The primary table averages loci equally:

| View | First, EVA | First, STA | Last, EVA | Last, STA |
| --- | ---: | ---: | ---: | ---: |
| ZL|strict-v1 | +0.4198 | +0.3025 | -0.3910 | -0.0728 |
| ZL|uncertain-split-v1 | +0.5095 | +0.4005 | -0.3696 | -0.0428 |
| ZL|uncertain-join-v1 | +0.5200 | +0.4022 | -0.1349 | +0.1644 |
| IT|strict-v1 | +0.4373 | +0.3602 | -0.4592 | -0.0988 |

All beginning contrasts remain positive under both equal-locus and equal-folio weighting. The ending contrast reverses sign for ZL join under both weightings: the equal-folio values are −0.0264 EVA and +0.1294 STA. ZL split also crosses zero with equal-folio weighting, from −0.1626 to +0.0092, although its equal-locus STA mean remains slightly negative. Strict ZL and IT endings retain negative means under both weightings.


A difference in magnitude across measurement scales is expected. The narrower useful observation is that the **qualitative sign can change** under a reversible documented representation. No significance test, interval, causal attribution or whole-manuscript estimate was registered or performed. This does not revoke E002's original, explicitly codepoint-based permutation result. E003's codepoint means and prior coverage totals reconstruct to numerical tolerance. H007 gains a second concrete measurement-sensitivity example; no broad language or cipher family is rejected.

Different spacing policies have different eligible sets; E008 pairs representations *within* each view. It is not a new matched-locus estimate of the effect of split versus join. ZL and IT remain separate witnesses, and their native conventions must not be interchanged.

## Implications for prediction and prior art

Exact round trips do not make every possible sequence of STA codes a distinct EVA string. For example, `J1,J1` and `K2` both decode to `ee` in the selected ZL table; only the latter is its canonical encoding. A unit-generating model must account for this ambiguity when assigning probability to the observable string. It must also avoid conditioning on an observed unit count that the character baseline never received. The [E009 draft](../experiments/E009_design_brief.md) addresses both with explicit summation and length normalization.

[Rozanova and Temerev's August 2026 preprint](https://arxiv.org/html/2608.17096v1) already investigates representation scale, token order and separator heterogeneity. Its public claims and methods were reviewed, not independently reproduced here. We make no novelty claim for unit sensitivity, fixed mapping or the broader unit-identification problem. Published aggregate/example exposure is logged; our own main validation/test outcomes remain unused.

STA's mapping was designed with knowledge of the manuscript, so it is external prior knowledge rather than a neutral alphabet learned only from our training folios. Independent image adjudication, stronger historical controls, comparable normalized prediction and a fuller novelty audit remain necessary before a paper or historical interpretation.

## Validation and reproduction

All **64 scientific tests** pass. Independent verification reconstructs 20,128 reference strings, all token/unit spans, all 7,834 locus and 268 folio metric rows, and aggregate means using exact rational arithmetic before comparison with saved floats. IT policies agree exactly. Earlier source/code/protocol/result/report hashes remain unchanged. Runtime was **8.75 seconds**, including the local reference build; outputs are about 2.9 MB including the figure. No GPU, Azure or continuing job.

- Results and execution hashes, [validation](../results/E008/v1/validation.json), tests
- Mapping inventory, conversion checks, reference build log
- Converted tokens and spans, eligibility ledger
- Per-locus metrics, per-folio metrics

`python tools/run_unit_audit.py --output results/E008/reproduction` writes a new run and refuses overwrites. It requires the pinned local sources and installed MSVC build path recorded in `logs/setup_scripts/build_E008_reference.cmd`. `python tools/verify_unit_audit.py` audits canonical v1; repeats retain the initial validation log. `python tools/plot_unit_audit.py` regenerates the explanatory figure. Cached third-party sources and compiler outputs remain local; hashes and research outputs are versioned.
