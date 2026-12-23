# E051 - Repeated-unit information beyond length and position margins

## Plain-language explanation

We examined the repeated-symbol fingerprint used in anagram language comparisons. This fingerprint ignores symbol names and their order. For example, ABAB and AABB both contain two copies of each of two symbols, even though their ordering is different.

A useful surprise is that the manuscript words contain fewer repeated units than our simple reference arrangements predict. We compared words of exactly the same length on the same physical group of pages. Then we made the comparison stricter by also preserving how often each unit occurs in each position. That explains part of the shortfall, but not all of it. The remaining difference appears in both transcriptions and both unit conventions, and it survives leaving out any one physical group.

This is repetition inside individual words, not the manuscript's tendency to reuse whole words. The artificial arrangements are not Hebrew or any other language, so the difference cannot identify a language or prove meaningful text. Our next check is whether the character model already learned these constraints from short sequences. If so, the fingerprint may add little beyond ordinary local spelling structure.

## Frozen scope and definitions

[Protocol](../experiments/E051_multiplicity_protocol_v1.md), [registration](../data/metadata/E051_preregistration.json). Every E049 word is retained, in separate witness/representation configurations. A multiplicity partition is the descending list of counts of distinct units. C(w) counts equal-unit position pairs: a word with counts(2,2) has C=2; counts(3,1) has C=3. It is invariant to bijective renaming and within-word rearrangement. We do not calculate a language distance or posterior.

POOL uniformly rearranges all unit slots within each physical-group/exact-length stratum. COLUMN independently rearranges each position column across words in the same stratum. Both preserve lengths and local unit inventories; COLUMN also preserves position-specific inventories. The saved exact formulas calculate their mean C without simulation. These are conditional reference expectations, not fitted historical generators. No shuffled STA sequence is decoded, filtered for canonicality or presented as possible handwriting.

## Results

Primary score: equal physical-group mean of equal-unit pairs per token, including uninformative strata. Negative residual means less repetition than the reference expectation.

| Witness / representation | Observed | POOL expectation | COLUMN expectation | Observed minus POOL | Observed minus COLUMN |
|---|---:|---:|---:|---:|---:|
| ZL / EVA | 0.548029 | 0.991720 | 0.663218 | -0.443692 | -0.115190 |
| IT / EVA | 0.550620 | 0.986675 | 0.657755 | -0.436055 | -0.107135 |
| ZL / STA | 0.196979 | 0.641023 | 0.372191 | -0.444044 | -0.175213 |
| IT / STA | 0.196666 | 0.634175 | 0.367417 | -0.437509 | -0.170751 |

Absolute values across representations use different units/lengths and must not be ranked as linguistic strength. Within each comparison, the observed and reference lengths are identical. The COLUMN expectation is lower than POOL by0.329/0.329 EVA pairs per token and0.269/0.267 STA pairs per token. Position preferences therefore account for part of the POOL shortfall, while additional within-word dependence remains.

All43 physical groups have negative POOL residuals in every configuration. COLUMN residuals are negative in40/43 groups for each EVA witness,41/43 ZL-STA and42/43 IT-STA. Positive exceptions remain in the saved folio tables. Leave-one-group-out COLUMN residual ranges are ZL-EVA[-0.124395,-0.109574], IT-EVA[-0.116148,-0.101936], ZL-STA[-0.179919,-0.172011], IT-STA[-0.175241,-0.167566]. These are descriptive deletion sensitivities, not confidence intervals or independent replications.

## Conditioning support

| Configuration | Folio/length strata | Singleton strata/tokens | Tokens in strata with at least two variable columns |
|---|---:|---:|---:|
| ZL EVA | 365 | 60 | 5,512 / 5,647 (97.61%) |
| IT EVA | 355 | 62 | 5,579 / 5,702 (97.84%) |
| ZL STA | 302 | 48 | 5,517 / 5,647 (97.70%) |
| IT STA | 292 | 53 | 5,587 / 5,702 (97.98%) |

Singleton COLUMN strata leave their words unchanged. Two variable columns are necessary, not sufficient, for multiplicity to change. These diagnostics demonstrate conditioning freedom, not statistical power. All strata remain included; there was no post-hoc support exclusion. Complete per-length partition histograms and repeated-token fractions are preserved without selecting convenient lengths or categories.

## Verification

Ten scientific tests verify the formulas by exhaustive tiny pooled/column permutations, plus known zero/positive/negative residuals, renaming, anagrams, degenerate lengths and unequal-length rejection. Independent verification reconstructed22,698 occurrences with226,152 explicit within-word unit-pair comparisons,1,314 strata,172 physical-group rows and46 length rows. Expectations and aggregation are exact rational arithmetic. All1,600 prior hashes remain intact. [Validation](../results/E051/v1/validation.json); full results. CPU run2.11seconds, no GPU/Azure or main holdout.

## Inference limits and next step

**Observation:** an order-invariant collision statistic is lower than these fixed marginal references. **Inference:** length/local inventories and independent position columns do not reproduce its first moment. **Not established:** a root system, language identity, semantics, the correct glyph alphabet, or the cause of the dependence. Orthographic adjacency restrictions alone might account for it. No null variability, significance level or noisy-language threshold is inferred from an exact mean.

The scalar C is one summary of the full multiplicity partition; matching it would not prove the complete fingerprint matched. E038 historical terminal-form controls remain unready, and their readiness rules cannot be silently repurposed as validated language corpora. [E052 design](../experiments/E052_design_brief.md) will test the already frozen E046 character baseline against the same EVA repetition statistic, with explicit conditioning on supplied length and no new fitting. STA transfer requires its own valid representation model and is not assumed.
