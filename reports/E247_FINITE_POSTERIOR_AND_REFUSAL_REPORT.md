# E247 — Exact probabilities expose ambiguity and false confidence

2026-10-04. All eight finite-control gates pass across139,800artificial input cases. The audit finds **38cases where the best hidden-path reading and the most probable whole-string reading have disjoint answer sets**, and114such records when model/key are fixed. Two exactly letter-renamed models are indistinguishable after averaging unknown keys. Every positive family-conditional whole-string distribution has at least two equally probable best readings. A correct probability calculation can therefore still refuse to identify a unique text or model.

These are bounded artificial controls for established probability/symmetry principles. No manuscript text, historical language or original modern encoder likelihood is modeled; no novelty or actual Voynich confidence claim follows.

## Fully specified probability experiment

The plaintext alphabet is two abstract letters(a,b), cipher characters are artificial bits(0,1), true lengths1..4are supplied and space-loss rates are0/3%/100%. Three positive normalized first-order models are A, its exact letter-renaming RENAMED_A, and UNIFORM. A starts(a2/3,b1/3)and prefers repeats3/4; RENAMED_A reverses its initial labels. Both bijective keys have prior1/2.

Six deliberately ambiguous unary/binary code-probability rows are frozen. Unary versus binary splitting is17/36versus19/36until a final single letter is forced; code choices are independent with replacement, spaces are independently lost. This is a new finite toy, not a source-faithful Naibbe deck, EVA alphabet, inferred plaintext length or historical model.

Four source-class priors are equal1/4: the three models and an explicitly defined BACKGROUND. Given true lengthL, that background draws observed bit length uniformly1..2L, independent unbiased bits and independent fair space cuts. The full observation space contains10/170/2730/43690packets at respectiveL,46600perrate/139800conditional(L,rate)cases. Some identical packets recur across conditions; these counts are not independent empirical samples.

We preserve72complete model/key distributions,67,890positive hidden paths, all latent mass/path maxima/tie counts, every model/key/whole-string posterior and all decisions. Plaintext probabilities condition explicitly on membership in the three modeled families; the background has no latent plaintext variable. A model evidence sums all keys and paths, while a string posterior additionally sums paths that reach the same string.

## Three exact lessons

**Label symmetry.** For every observation, A and RENAMED_A have identical integrated evidence and source posterior under a uniform unknown-key prior. Joint plaintext probability is invariant under flipping a↔b; no unique best plaintext exists. This is a mathematical identifiability limit for these exact renamed models, not proof that real Hebrew, Latin or English are indistinguishable. Independent information must break the particular symmetry of a candidate model before that model can claim a unique interpretation.

**Known-key information.** AtL1andpacket('1'), the supplied identity key gives likelihood1/6underAand1/12underRENAMED_A. Averaging the two unknown keys makes both likelihoods1/8. Thus an externally fixed key assignment can distinguish them in this control. It is an illustration, not an independently established manuscript anchor or unique-decipherment theorem.

**Paths versus texts.** There are38joint cases and114known-model/key records with disjoint maximum-path and summed-string modes. The first saved joint example hasL3, rate0, packet['1', '00'], best-path texts['aaa', 'bbb']and most-probable whole texts['abb', 'baa']. All ties are retained. The example's exact posterior is saved separately. A maximum-path reading cannot automatically be labeled the most probable whole text. Neither probability establishes meaning.

## Fixed refusal rule and its errors

The declared rule refuses atP(BACKGROUND|packet)>=3/4, calls FAMILY_SUPPORT at<=1/4, otherwise AMBIGUOUS. No threshold was fitted or retuned. False support below means the chance this artificial background produces a FAMILY_SUPPORT decision; false refusal means a modeled family generates a REFUSE decision. Exact fractions are saved in case_metrics.json; displayed percentages are rounded.

| True length | Space loss | Background false support | A/RENAMED_A false refusal | UNIFORM false refusal | Joint path/string disjoint packets | Known-model/key disjoint records |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 37.5000% | 0.0000% | 0.0000% | 0 | 0 |
| 1 | 0.03 | 37.5000% | 0.0000% | 0.0000% | 0 | 0 |
| 1 | 1 | 37.5000% | 0.0000% | 0.0000% | 0 | 0 |
| 2 | 0 | 22.6562% | 0.0000% | 0.0000% | 0 | 0 |
| 2 | 0.03 | 22.6562% | 0.1107% | 0.1328% | 0 | 0 |
| 2 | 1 | 17.9688% | 0.0000% | 0.0000% | 0 | 0 |
| 3 | 0 | 14.6484% | 0.0000% | 0.0000% | 2 | 4 |
| 3 | 0.03 | 14.9251% | 0.3095% | 0.4595% | 4 | 10 |
| 3 | 1 | 6.4453% | 0.0000% | 0.0000% | 2 | 10 |
| 4 | 0 | 12.2131% | 0.1553% | 0.5950% | 8 | 10 |
| 4 | 0.03 | 13.1107% | 0.4687% | 1.0566% | 20 | 46 |
| 4 | 1 | 5.7556% | 0.1466% | 0.5924% | 2 | 34 |

The explicitL1packet('0')is accepted with background posterior1/7, yet that background generates it with probability1/4. Over the wholeL1background distribution, false support is3/8. Acceptance is therefore not proof of a true source or plaintext, even when probabilities normalize exactly.

This background is deliberately simple and differs from the family in output formatting/support. Refusal may recognize that difference. It does not cover unknown medieval scripts, copying generators, unmodeled languages or out-of-family encoders. These priors/thresholds cannot be transferred to native Voynich or called calibrated historical confidence.

## Independent correctness and resources

All26corruption/API/normalization fixtures pass. An independent component-first recursion draws one/two basis letters, maps them through keys and multiplies character/code/boundary factors locally. Production instead enumerates whole plaintext strings before partitions and space masks. The verifier imports neither production generation nor posterior functions for expected values.

All72generation records and139,800posterior rows match exactly, including latent weights/counts/ties,72family and12background normalizations, model/key/string posteriors, symmetry, witnesses, thresholds and exact decision probabilities. All prior hashes remain exact. Guarded primary29.14s/audit62.19s, current results1.93MiB, no physical storage events. No new source/native/CAL/FINAL/public confirmation, GPU, Azure, reset, publication or contact.

## Research decision

Keep maximum-path objectives labeled as such. Preserve key/model/text ambiguity instead of selecting a visually plausible unique winner. A future historical posterior needs a normalized generative encoder with a defensible length/stopping distribution, key/model priors, wider unknown-source alternatives and independent evidence. E249broader hidden-key capacity test is running separately; strict E205native compatibility failure is unchanged. No native posterior rollout follows this toy qualification.

## Plain-language explanation

**Question.** If a decoder gives a convincing answer, how much can we trust it?

**Approach.** We built a tiny artificial cipher where every possible answer and its probability can be calculated, including random input. A separate program checked every result.

**Findings.** The same evidence can support equally good readings or models. The single best way of decoding is sometimes different from the most probable complete text. Random input can sometimes pass an acceptance rule.

**Limitations.** This toy does not reproduce Voynich or tell us its language. Its error rates depend on deliberately chosen artificial models and priors.

**Next step.** Use these checks to prevent false confidence while testing whether the practice decoder can recover hidden keys on broader passages. A manuscript claim still needs independently supported writing rules and meanings.

[Protocol](../experiments/E247_finite_posterior_protocol_v1.md), exact probabilities, path/string example, [audit](../results/E247/v1/validation.json).
