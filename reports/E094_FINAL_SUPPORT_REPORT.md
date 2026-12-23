# E094 — Exact support caps for compatible final symbols

Completed 2026-09-27, America/Chicago. Training-only conditional mechanism test. No native holdout access, new symbol units or language identification.

## Plain-language explanation

We asked how many manuscript words could contain a Hebrew-like ending form under the exact scrambling model studied earlier. A compatible set of symbols must never contribute more than one occurrence to any word. We searched every permitted set and counted the most words it could cover.

The result corrects an overly simple reading of the earlier rare-sign observation. The largest set of compatible symbols is not necessarily the set covering the most words. A smaller set can include the common transcription symbol q. In the two primary literal transcriptions, the maximum coverage is about18.4% and18.7% of words. Our two modern Hebrew controls use final forms in25.1% and23.5% of words.

That difference is worth retaining, but it does not prove Voynich is not Hebrew. The unknown text could have a different distribution, and the result changes sharply when uncertain word boundaries are joined. It is an exact limit on one specified representation and mechanism, not a translation or universal statement about Hebrew. Next we will check whether the five individual final forms could have a plausible distribution, rather than looking only at their combined total.

## Assumptions and exact proof

The [registered contract](../experiments/E094_final_support_protocol_v1.md) retains E084:22 ordinary identities and5 distinct finals; at most one final occurrence per word; finals realized before arbitrary word-internal permutation; fixed injective substitution; unchanged units, multiplicities and boundaries; no folding or errors. These are not asserted as universal historical practice.

A symbol repeated within any word is ineligible. Two symbols that co-occur cannot both be finals. For a compatible subset, each word contributes0 or1 occurrence, so supported word count equals the sum of member occurrence weights. We enumerate every compatible subset of size0–5 for inventory-feasible configurations. Missing-allowed additionally requires at least max(0,N-22) observed finals; observed-five requires exactly5. All maxima, ties, token witnesses and physical-group denominators are preserved. Infeasible cases receive no numeric support estimate.

## Primary strict witness-matched results

The unchanged primary cohort has679 common loci and43 physical groups. Witness tokenization remains separate.

| Witness / units | Word occurrences | Missing-allowed support cap | All-five-observed support cap |
|---|---:|---:|---:|
| IT / EVA | 5,702 | 1,049 (18.397%) | Infeasible: no five-set |
| ZL / EVA | 5,647 | 1,056 (18.700%) | 1,056 (18.700%) |
| IT / STA | 5,702 | Infeasible:37 units exceed27 identities | Same |
| ZL / STA | 5,647 | Infeasible:37 units exceed27 identities | Same |

The IT maximizing missing-allowed set is `{g,q,x}`. ZL's maximizing set is `{g,j,q,u,x}` for both endpoints. These are transcription labels, not sound assignments. Choosing a maximizer proves a bound; it does not select an actual final-form mapping. The mechanism permits within-word permutation, so a symbol's observed initial or final position is not assumed to be its original position.

The IT missing-allowed feasible subset space has28 subsets and minimum support0; ZL has186 subsets and minimum support1. ZL observed-five has26 subsets, minimum support20 and maximum1,056. These are extrema, not assertions that all intermediate support counts are attainable.

## Sensitivity and controls

All16 STA panels remain inventory-infeasible. IT EVA missing-allowed caps range16.792–18.397%. ZL strict EVA caps are18.620–18.700%; uncertain-split caps17.019–17.041%; uncertain-join caps only0.303–0.306%. All IT observed-five panels remain infeasible. All32 configurations, memberships and outcomes are retained; overlapping panels are not independent replications.

This strong boundary sensitivity matters. Joining uncertain adjacent material can create repeated occurrences in a word and disqualify a previously compatible common symbol. The mathematical bound is exact for its input, while the historical word-boundary and symbol-unit assumptions remain unresolved. No policy is chosen because its result looks favorable.

| Modern Hebrew control | Words | Words with a final form | Rate | Multiple or nonterminal finals |
|---|---:|---:|---:|---:|
| Existing biblical fitting selection | 20,000 | 5,014 | 25.070% | 0 |
| Independent introduction export | 2,041 | 479 | 23.469% | 0 |

All5,493 final-form occurrences obey the tested constraint in these normalized controls. They are source-specific modern electronic observations, not a universal lower bound for medieval Hebrew. We do not turn their rate difference from native caps into a p-value, an unconditional language rejection or an assumed noise requirement.

## Validation deviation and independent verification

The original eight-test suite had one error: its empty-corpus fixture invoked the older graph builder on an unsupported empty input. The new weighted-bound function was not reached by that fixture. The PowerShell command sequence nevertheless continued into production after the external test returned nonzero. This pre-run gate failure is explicitly preserved; the original suite is not reported as passing.

The [documented repair](../experiments/E094_validation_repair_v2.md) adds a separate corrected nine-test suite that constructs an empty graph directly and also checks the older builder's rejection contract. Production code, original tests, input/output versions and scientific endpoints are unchanged. The failure reproduction is timestamped after production and labeled accordingly.

Independent direct-word verification subsequently reconstructs all32 configurations, tests3,110 candidate subsets with27,619,306 literal word/subset checks, verifies32,351 maximum-support token witnesses, and audits all22,041 Hebrew control words. The corrected9 tests and5,048 prior unique hashes pass. [Validation](../results/E094/v1/validation.json). Future dependent runs are gated on explicit successful subprocess exits.

## Warranted conclusion and next step

The prediction of uniformly tiny native support was too strong: maximum-cardinality rare sets did not characterize maximum support. The resulting18% primary caps still constrain the exact preserved-final mechanism, but the modern comparison and representation uncertainty prevent a broad language conclusion.

A final fixed follow-up will report the full sorted per-final support profile and rankwise upper bounds, including missing finals as zeros, without picking a favorable correspondence. This tests whether aggregate support conceals a concentration in one symbol. Then close further exact-constraint tuning absent new historical or representation evidence.
