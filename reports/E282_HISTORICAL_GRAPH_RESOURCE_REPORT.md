_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E282: historical shared-prefix resource pilot

All three operational predictions and the complete independent numerical audit PASS. No rates were fitted and no held-page or native text was decoded. [Protocol](../experiments/E282_historical_graph_resource_protocol.md); [validation](../results/E282/v1/validation.json).

## Scope and findings

The pilot uses the same 400 training observed strings, 500 occurrence counts and five finite source priors as E280. Marker surfaces, literal identities, source language and expanded-word dictionary frequencies remain supplied. Consumption bound eight is development-informed. No abbreviation expansion spelling table or occurrence action paths enter the graph.

Every original candidate is retained: 129,788 bindings, including the entire-dictionary ambiguous observation. The graphs contain 798,411 states and 1,416,315 edges in total. All 400 observations compile and score below the prospectively fixed 300,000-state/3,000,000-edge per-graph caps, with zero evidence errors. E280's different failed 10,000-candidate gate is unchanged.


## Verification

The separate suffix/prefix per-word dynamic recurrence checks all 129,788 conditional probabilities, posteriors and expected action/opportunity moments, every observation evidence and all five aggregate fold statistics. It imports no producer graph or statistic kernel. Independent exhaustive reference fixtures cover 9,654 short cases; all 25 graph scientific fixtures pass. Candidate completeness comes from the previously independently scanned E280 sets and is checked unchanged here.


## Next experiment

Register a 60-update per-fold historical length-only latent fit from zero parameters, using the unchanged E280 raw training groups and lexical priors. Evaluate uniform and fitted models on the existing 500 repeated-development E272 targets, computing new complete wildcard inverses rather than reusing supplied-expansion candidates. Keep closed-dictionary omissions, zero evidence and full-support density failures. Compare against the already frozen RAW predictive model. E278 used a different open/lexical mixture prior and known spellings, so comparisons with it are descriptive and not a matched spelling-only ablation.

## Plain-language explanation

**Question.** Can the new method handle the large historical dictionary search without a costly machine run?

**Approach.** I built the complete training searches, scored them once with neutral abbreviation preferences, measured time and memory, and checked every original-word probability separately.

**Findings.** The calculation is correct and inexpensive: about a tenth of a second per scoring pass and about 168 MB peak memory. We can now run fitting without removing difficult alternatives.

**Limitations.** Fast scoring does not make an ambiguous reading correct. The historical test still supplies a language dictionary, ordinary letter values and known marks. No Voynich text was decoded.

**Next step.** Let the model learn mark-length preferences, then test whether it reconstructs historical originals and predicts the actual written text better than the baseline.
