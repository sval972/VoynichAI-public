# E2194. Earlier material helps unfamiliar forecasts while span boundaries remain unresolved

## Plain-language account

We compared two ways to reuse earlier recorded writing on the same page. One may keep copying through a recorded space. The other stops at the edges of recorded words. Both can start and end inside a word and can return to the same short-context spelling model. We predicted spaces and word counts, while supplying the length of each noninitial line tail.

Reusing earlier material improved forecasts of spellings absent from the fitting pages. The continuous version improved the overall score against the fresh reference in both transcriptions. Its overall advantage over word-bounded reuse stayed inside the chosen practical-equivalence margin. This leaves the choice between those mechanisms unresolved. A spelling absent from fitting may already appear earlier on its query page, so this result leaves the origin of genuinely new forms uncertain.

All three models generated too few exact repeats and single-sign relatives. Both reuse models also generated excess unfamiliar forms. Around 16–18% of generated tails had a leading, trailing or doubled space. The supplied-length process leaves line completion and basic token formatting poorly modeled. The observed zero formatting-failure rate follows the representation that joins recorded nonempty words with single spaces.

The useful next question is whether the unfamiliar-word benefit requires an earlier complete word, or whether smaller pieces improve the probability of a new form. A complete comparative law should predict record endings and account explicitly for the token-format convention. These observations concern heavily reused training text and related transcriptions. The historical mechanism, written units and meanings remain unresolved. The study falls short of the certified intermediate-breakthrough standard.

## Exact native result and information budget

Freeze `d32b5f7b7311cb36d1404fa5616e0b583cbc43d6`. Outcome SPAN_BOUNDED_EQUIVALENT. Both exact new strict E008 producer/auditor admissions are consumed and closed.

ZL keeps 682 noninitial tails, 5000 words and 30141 codepoints including spaces, in 43 groups. IT keeps 1575 tails, 12676 words and 74892 codepoints, in 45 groups. Fits use three original physical folds, a fourth calibrates onset and persistence, and the fifth assesses complete probabilities. Every target tail remains in the denominator. The actual manuscript first word is omitted under the inherited source projection. N and original page/record order are supplied layout information. Query word counts, individual widths and spaces are predicted.

Source addresses are literal EVA codepoints, including spaces, with a common last-512-address limit and forced episode ends at original retained record breaks. A source address may fall inside a multicodepoint transcription unit. The source bank is empty for 87 ZL/96 IT tails and truncated for 183/821. Query prefixes cannot enter their own donor bank. Earlier original tails supply prediction histories, while earlier generated tails supply generation histories.

Each model has normalized prefix densities. Both reuse laws fit their two parameters independently under the same twelve-step equal-group Beta MAP procedure. The fit is local and bounded. No global optimum is certified. Durations differ between laws because the word-bounded version has extra forced stops. The comparison measures these complete laws rather than assigning the difference to a single historical cause.

## Complete-tail score comparison

Equal-physical-group bits per original codepoint, 2000 paired resamples, .005 point and all-deletion margin with the existing signed-range rule. FULL support is 682/43 and 1575/45, passing 200 tails/20 groups.

| View | Contrast | Mean [range] | Status |
| --- | --- | ---: | --- |
| ZL_EVA | SPAN_BOUNDED | 0.00130 [-0.00016, 0.00297] | EQUIVALENT |
| ZL_EVA | SPAN_FRESH | 0.00872 [0.00283, 0.01709] | POSITIVE |
| ZL_EVA | BOUNDED_FRESH | 0.00742 [0.00198, 0.01467] | OPEN |
| IT_EVA | SPAN_BOUNDED | 0.00314 [0.00138, 0.00493] | EQUIVALENT |
| IT_EVA | SPAN_FRESH | 0.01372 [0.00899, 0.01890] | POSITIVE |
| IT_EVA | BOUNDED_FRESH | 0.01058 [0.00637, 0.01513] | POSITIVE |

Both full SPAN–BOUNDED ranges lie wholly within ±.005, with deletion points inside that margin. BOUNDED–FRESH in ZL has a positive range and a deletion minimum .004495 below the .005 requirement, so it remains OPEN. IT's SPAN–BOUNDED mean is positive with a positive range, while its full range still lies inside the equivalence margin. Neither detail changes the primary classification.

## Contributions of recorded word blocks

The following uses bits per recorded word block. A block includes its letters and following gap when present. These are retrospective contributions to the already formed full prefix probability. The target's fitting class is supplied only for reporting. Final blocks end at given N. Class-specific averages and full bits-per-codepoint averages use different denominators.

| View and class | Contrast | Mean [range] | Status |
| --- | --- | ---: | --- |
| ZL_EVA UNFAMILIAR | SPAN_BOUNDED | 0.02284 [0.00323, 0.04380] | OPEN |
| ZL_EVA UNFAMILIAR | SPAN_FRESH | 0.23517 [0.16240, 0.32877] | POSITIVE |
| ZL_EVA UNFAMILIAR | BOUNDED_FRESH | 0.21233 [0.14479, 0.30317] | POSITIVE |
| ZL_EVA FAMILIAR | SPAN_BOUNDED | -0.00437 [-0.00998, 0.00212] | EQUIVALENT |
| ZL_EVA FAMILIAR | SPAN_FRESH | -0.04650 [-0.06421, -0.02985] | NEGATIVE |
| ZL_EVA FAMILIAR | BOUNDED_FRESH | -0.04213 [-0.05813, -0.02707] | NEGATIVE |
| IT_EVA UNFAMILIAR | SPAN_BOUNDED | 0.04275 [0.01971, 0.06538] | POSITIVE |
| IT_EVA UNFAMILIAR | SPAN_FRESH | 0.35073 [0.28288, 0.42857] | POSITIVE |
| IT_EVA UNFAMILIAR | BOUNDED_FRESH | 0.30798 [0.24277, 0.37802] | POSITIVE |
| IT_EVA FAMILIAR | SPAN_BOUNDED | 0.00859 [-0.00167, 0.01951] | EQUIVALENT |
| IT_EVA FAMILIAR | SPAN_FRESH | -0.01876 [-0.03899, 0.00293] | OPEN |
| IT_EVA FAMILIAR | BOUNDED_FRESH | -0.02735 [-0.04435, -0.00753] | NEGATIVE |

Unfamiliar support is 1452/43 ZL and 2877/45 IT, with familiar support 3548/43 and 9799/45. All word-block gates pass. The unfamiliar SPAN–BOUNDED ZL point exceeds .02 and has a positive range, but its deletion minimum .017860 misses .02. It remains OPEN. The IT unfamiliar gain passes. These companions preserve the full practical-equivalence result.

## Generated joint checks

Nineteen complete held-page cohorts per law use causal generated source histories, with original N and record/page layout supplied. Word runs are identified for counting while every formatting failure remains. Group-average generated means are below. Exact and distinct rates are per 1000 within-tail unordered word pairs. Unfamiliar and invalid-space columns are percentages. Word-count statistics weight physical groups equally.

| View/law | Words per tail | Unfamiliar % | Exact /1000 | Distinct one sign /1000 | Invalid space % |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL_EVA FRESH | 6.548 | 33.98 | 5.069 | 12.413 | 16.00 |
| ZL_EVA SPAN | 6.514 | 37.18 | 4.315 | 10.256 | 17.16 |
| ZL_EVA BOUNDED | 6.496 | 36.53 | 4.252 | 11.215 | 16.43 |
| ZL_EVA observed | 6.499 | 33.13 | 9.276 | 19.655 | 0 |
| IT_EVA FRESH | 7.324 | 27.84 | 4.476 | 10.593 | 17.38 |
| IT_EVA SPAN | 7.344 | 31.08 | 4.308 | 11.345 | 17.55 |
| IT_EVA BOUNDED | 7.309 | 30.60 | 4.474 | 11.994 | 17.23 |
| IT_EVA observed | 7.267 | 25.52 | 9.843 | 17.847 | 0 |

All word-count checks pass the fixed mean/range rule. All exact-repeat, distinct-relative and formatting checks fail. The unfamiliar check passes only for FRESH ZL. The complete generation panel therefore fails for every law/view. Exact observed rates reproduce the established original within-line recurrence census. The generation record retains every original cohort string, seed, hash, zero-denominator count and integer moment.

The copied-source forecast can benefit from actual earlier forms. During generation its bank consists of its own earlier inventions. The joint failure identifies that gap as part of these tested laws' inadequacy.

## Fitted parameters

Ranges across the five reserved calibration rotations. These are raw onset and persistence parameters. Forced source/word ends shorten the effective episode duration.

| View/law | Onset | Persistence |
| --- | ---: | ---: |
| ZL_EVA SPAN | 0.0071–0.0399 | 0.5177–0.7869 |
| ZL_EVA BOUNDED | 0.0064–0.0365 | 0.4933–0.9134 |
| IT_EVA SPAN | 0.0069–0.0345 | 0.7042–0.7485 |
| IT_EVA BOUNDED | 0.0060–0.0244 | 0.6628–0.8903 |


## Correctness, failed preparation and closure

Native producer283.130s/auditor420.448s, peak150138880 bytes, maximum audit difference3.638e-12. The separate output verifier reconstructs source/fold/stock bookkeeping, score partitions, group inference, generation moments and the decision. It independently replays every generated history using the emitted fits and no corpus reopening. All pass.

The first invented full run failed because an unused source_line_end field was absent from the inherited projection. The corrected projection retains the actual start, locus and source word indices, leaving end spans unknown. Its next invented producer reached the self-imposed240s estimate. Before any native data admission, the documented local resource plan moved to750s/phase. Both original runs and retired audits remain. The final invented phases completed in380.479/582.354s. The independent hidden-path qualification has13104 checks, twelve decision controls and84 shared scientific regressions pass. Actual native phases had no failure or retry.

Exact native passes close with their original source checksum, separate witnesses and exposure roles. Current N, source-memory, formatting and strict-reading assumptions define the conclusion. Park this exact across-space versus word-bounded parameter family. Next select a comparison of productive pieces and complete-word availability with genuinely different new-form predictions, checking old copy/recombination results first. Latest official weekly59% used,41% remaining, Goal ACTIVE.

[Protocol](../experiments/E2194_CONTINUOUS_SPAN_REUSE_PROTOCOL.md) | [Candidate packet](../experiments/20261118_CONTINUOUS_SPAN_CANDIDATE_PACKET.md) | Independent native receipt | Closure
