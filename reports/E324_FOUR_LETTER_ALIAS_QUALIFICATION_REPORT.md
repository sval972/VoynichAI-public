# E324: four-letter key and source-alias qualification

Independent exhaustive reference audit PASS; 4/4 registered gates PASS. The larger family contains 48 distinct conditional output profiles, each with 24 equivalent labelled descriptions. This is a mathematical qualification on artificial data; it is not key recovery or a Voynich reading. [Frozen protocol](../experiments/E324_four_letter_alias_qualification_protocol.md); [independent validation](../results/E324/v1/validation.json).

## Observations

Two supplied proper-EOS source profiles, all 24 literal keys from four source letters to four single-codepoint Greek glyphs, B=2, background probability 1/5, four background units and no spelling rules. All 21 raw outputs of lengths zero through two are explicitly conditioned on their candidate's own finite-window normalizer. We preserve original source counts, source-word spellings and view provenance. This study does not claim an unconditioned corpus distribution.

All 1,008 base output bins and 265,968 original-word joint terms agree with an independent raw mapped-writing-path enumeration. For each of the 48 base hypotheses, coherently relabel the source and conjugate the key through all 24 letter permutations. All 24,192 alias bins agree exactly. The independent audit also checks 5,040 source transition bindings and 16,368 word priors. Literal conjugacy and the length-dependent channel denominator prove equivalence in this particular no-rule channel, rather than assuming equivalence for arbitrary writing systems.

Exact whole-profile equality produces 48 observable classes; no post-outcome profile tuning or tie-breaking was used. Uniform prior over all 1,152 labelled hypotheses collapses to 48 equally weighted classes here. The implementation separately tests unequal description multiplicities, where uniformly weighting collapsed classes would change the prior.

The 341 finite source words are pushed through all letter permutations without discarding probability. A word using zero, one, two, three or four distinct letters has respectively 1, 4, 12, 24 or 24 renamed alternatives. Within a permutation orbit the alias-averaged probability is equal. Empty words are exceptional; a universal 24-fold word bound would be incorrect. Individual source/key descriptions remain capped at posterior 1/24 under the declared equal-alias prior. All 14 scientific fixtures pass, including exact underflow, invalid inputs, multiplicity and source preservation.

Registered gates:

- all1008_base_bins_265968_original_terms_exact: **PASS**.
- all24192_alias_bins_source_bindings_pushforwards_orbits_valid: **PASS**.
- all14_fixtures_multiplicity_input_preservation_valid: **PASS**.
- operational_900seconds_peak1GiB: **PASS**.

Producer 93.239s, peak 28.72 MiB. Independent arithmetic 66.657s; total including prior-hash retention 377.807s; 35,500 prior hash bindings intact. Closed guards 94.954/379.205s with no physical storage events. CPU only; no native or protected text, new downloads, Azure, publication, researcher contact or reset.

## Inference, limits and next step

The source/key naming symmetry grows from two alternatives in the earlier two-letter control to 24 alternatives here. More observed artificial text can identify an output distribution while leaving those alternatives indistinguishable. This is an identifiability limit under the declared family and prior, not a statement that real languages or real Voynich readings have these same probabilities. Supplied source profiles, background inventory, bound and channel remain major assumptions. Next run preregistered blind four-letter recovery and reserved prediction, then test refusal when the generating source is outside the candidate family. No language, key, sound values or meaning is established.

## Plain-language explanation

**Question.** Before trying to recover a hidden alphabet, can our calculations recognize cases where several answers are equally possible?

**Approach.** Build a small artificial four-letter writing system, try every alphabet ordering, and check every probability using a separate calculation.

**Findings.** There are 48 different observable patterns. Each has 24 equally valid descriptions if we rename the source letters and adjust the key together. All calculations agree, and renaming words preserves their total probability.

**Limitations.** We supplied the source patterns and writing rules. This does not identify the manuscript's language or translate any word. A model can be confident about a pattern without knowing what its letters mean.

**Next step.** Hide the generating pattern and test recovery on new artificial data, then deliberately leave the true source out to see whether the method knows when to refuse.
