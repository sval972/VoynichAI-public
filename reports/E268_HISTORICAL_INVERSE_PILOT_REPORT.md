# E268 — Training-only vocabulary recovers 87 of 100 abbreviated historical words

2026-10-04. All three registered predictions and independent scientific checks **PASS**. The frequency-prior inverse model recovers 87/100 original editorial word forms; uniform vocabulary recovers 76/100. The held target word and its length are not decoder inputs. **This is a known learned writing-channel/source control, not an unknown Voynich key or translation.**

## What was hidden and what was supplied

Reuse the five sealed E267 FULL_POSITION historical channels without tuning or refitting. Their abbreviation actions were learned from aligned words on other page events. Source vocabulary and word counts use only the corresponding training indices. The decoder receives an abbreviated surface and a prior name, and computes the normalized posterior by summing P(canonical word) × P(surface|canonical word). Conditional channel paths are marginalized before comparing complete words. The finite source prior supplies vocabulary and a length distribution; it never receives the held target length.

Training vocabulary sizes by fold are 12675, 11913, 11815, 11593, 11677. The frequency prior smooths word occurrence counts by 1/2; the second prior is uniform over the same vocabulary. Both are proper distributions. This is a strong source constraint: a word absent from training has zero prior and cannot be read by either model. The sign/expansion mechanism is known from other aligned historical pages. Voynich offers no equivalent verified training dictionary.

Select 20 originally changed words per fold by a frozen source-ID hash, without filtering on support, word length or known vocabulary. All 100 targets and their original Unicode/source references remain. Each has an original query, fixed codepoint permutation and sentinel-appended query, under both priors: 600 inverse records. Already exposed one-edition material, repeated words and related page events make this developmental prediction rather than a new independent corpus.

## Complete original-word result

All denominators below include every selected original, including absent vocabulary and zero support. “Supported” means at least one candidate receives positive probability, not that the answer is correct. The true-word posterior is zero for a missing candidate.

| Prior | Exact modes /100 | Supported /100 | True word absent | True word not a positive candidate | Wrong mode with posterior ≥99% | Mean true-word posterior |
|---|---:|---:|---:|---:|---:|---:|
| FREQUENCY | 87 | 89 | 11 | 12 | 1 | 0.860790 |
| UNIFORM | 76 | 89 | 11 | 12 | 1 | 0.746497 |

Eleven true words are outside the training vocabulary; twelve are not positive candidates, including one additional known-word channel failure. Frequency information resolves some ambiguity better than uniform weighting, but neither mode nor a high posterior supplies a historical meaning or language identification. The same 100 words under two priors are paired cases, not 200 independent examples.

The whole-word posterior sums all valid component paths. Signature filtering uses only possible first/last output codepoints and attainable observed lengths, never the target's canonical length; Cartesian products are conservative supersets. The independent full-vocabulary scan confirms no positive word was pruned.

## Perturbation and confidence stress

Thirty-three of the 100 fixed permutations print exactly the original string; all remain in the records. Of the 67 altered strings, four are supported under both priors. All four have posterior ≥99% under frequency weighting, and three under uniform weighting. These may be other legitimate words, so they are not proved semantic false acceptances. They nevertheless show that this confidence number must not be treated as a test of meaning.

Each prior also assigns ≥99% posterior to one wrong **original** answer. This is a direct failure of that confidence bin as a guarantee on this pilot. No threshold was calibrated or adopted. All 100 sentinel queries receive zero evidence under each prior because U+10FFFD lies outside the entire fitted output alphabet; that is a mathematical out-of-support check, not a discovery about rejecting meaningful versus meaningless text.

## Scientific correctness and operations

All 26 fixtures pass. Complete toy output enumeration checks 312 inverse queries under the two proper priors, with evidence mass exactly one and pruned/exhaustive agreement. Independent arithmetic reconstructs all target hashes, permutations, word counts and 59,673 training-word signatures. It scans all vocabulary words for every original and perturbed query: 2,386,920 Boolean support checks without production pruning, followed by 361 exact positive likelihood checks. All 600 evidence/posterior/length/mode/truth records, priors, complete positive candidates and predictions agree exactly. Prior source/artifact seals pass.

Primary 31.13 seconds; independent audit 82.69 seconds. No storage events, new source, native/protected split, GPU, Azure, reset, publication or contact. The small closed vocabulary and learned mechanism, rather than raw compute, currently determine this pilot's limits.

## Decision and next step

Retain the positive known-mechanism result and all 13 frequency-prior errors. Next register a proper open-vocabulary source that generates canonical words and EOS, using exact case/Unicode and the same trained channel. Inverse candidates should include every finite raw-to-expanded action preimage; total probabilities must sum all paths without a supplied length or target dictionary membership. Compare a character source with a fixed lexical/character mixture on these same adaptive pilot cases, preserving missing actions, out-of-alphabet characters, resource limits and misleading confidence. No native sign mapping follows from this result.

## Plain-language explanation

**Question.** If we hide the editor's expanded answer, can our model read an abbreviated word from another page?

**Approach.** We learned abbreviation rules and a word list on other pages, then considered every possible word in that list. We did not tell the model the answer or how long it was.

**Findings.** Word-frequency information recovered 87 of 100 answers, compared with 76 when every known word was equally likely. That is a useful real historical control.

**Limitations.** Eleven answers were missing from the word list, and one wrong answer still looked over 99% certain. We already know this historical writing system from aligned training pages; that advantage is unavailable for Voynich.

**Next step.** Let the model propose words outside its training list, then test whether it gains coverage without becoming more confidently wrong.
