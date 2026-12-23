_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E576 — The fixed connected sample is unavailable

The prospective two-unit selection rule refuses before inference. Its original seed reaches only 1 distinct eligible word type(s), fewer than the required four. There are 27 eligible types in the already exposed training source, but the registered rule does not permit replacing the seed with another component. No solver input, codebook inference or reading query was produced. P2–P5 remain NOT_EVALUATED.


Before registration, a development fixture used an eight-character codeword despite the intended maximum seven. The builder correctly refused it. The original fixture source and full stderr are preserved, and only the fixture's final value was corrected before qualification/registration. This did not alter the production selection rule or expose source outcomes.

The planned inference pipeline was explicitly copied from E574 with disclosed experiment-path substitutions; the audit adds connected-selection reconstruction, exact codebook reuse and symmetry summaries. All original sources remain unchanged. These inference stages were not executed after refusal. No new native text, GPU, Azure, publication, contact or reset.

## Plain-language explanation

**Question.** Can the original seed word supply a small sample in which words share characters?

**Approach.** We fixed an earliest-overlap rule before looking for the sample, then checked the available words independently.

**Findings.** Not under the strict two-character rule. The required sample cannot be formed, so there is no new decoding result.

**Limitations.** This says nothing against Sanskrit, other scripts or the broader method. It concerns this exact source and selection rule.

**Next step.** Measure shared structure under broader word-length limits on the same exposed training text, with new prospective rules before another inference run. Do not silently substitute a more convenient sample here.
