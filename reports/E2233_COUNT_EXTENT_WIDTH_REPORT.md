_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2233 — Individual word lengths under supplied record count and extent

Status: **CLOSED / WIDTH_PROFILES_WITHIN_PRACTICAL_BAND.** Producer, auditor, final output reconstruction and closure integrity checks pass. The original running draft is preserved in results/E2233/runtime/report_running_draft.md.

## In plain language

**Question.** Earlier spelling models were told every word's length and still produced too few related spellings. Does that supplied pattern of lengths contribute to the mismatch? Here the models receive a record's total length and word count, then choose the individual word lengths and spellings themselves.

**Approach.** Three rules share the same previously fitted spelling mechanism. One treats all possible positive word-length partitions equally. Another uses length preferences from the fitting text. The third updates those preferences as words on the current page are observed or generated. The comparison checks both complete-record prediction and whether newly generated text matches the manuscript's unfamiliar words and relationships between words.

**Findings.** Learned length profiles predict much better than uniform partitions. Updating the profile on the current page adds only .00163 / .00099 bits per original codepoint, within the frozen .005 practical band in both readings. The page-updated generator matches unfamiliar words and exact repeats within and across records, but still produces too few distinct one-sign relatives. Adjusting for word length and familiarity leaves a positive shortage in both readings. Supplying every individual word length was therefore insufficient to explain this discrepancy in the tested H_FRESH models. Uniform lengths overproduce raw relatives while retaining a positive adjusted shortage; a raw count alone can be misleading.

**Limits.** Record extent, word count, layout and page identity are supplied. In particular, average word length is therefore supplied. The study does not generate a complete manuscript or establish its language, meaning or historical writing procedure. The two readings share physical manuscript groups and are extensively reused training evidence.

**Next step.** Review E2232 and E2233 together before selecting the next comparative package. The remaining problem is the distribution of related spellings, rather than a demonstrated need for stronger page-specific length updates. No model qualifies for confirmation as an adequate generator, and these findings do not justify a new length-profile tuning grid. Earlier productive-family, recombination, grammar and core results must constrain selection.

## Frozen comparison

The protocol is experiments/E2233_COUNT_EXTENT_WIDTH_PROTOCOL.md. Actual freeze is `6e4e91422ef197a7d3056a5d03d00e30e5ac99b5`, with 10,996 identity bindings. Sources are the successful E2232 recovery producer and the original E2228 model packet, admitted as separate exact derived TRAIN files. No raw transcription, manuscript image, protected corpus, outside source or old ancestor body enters this study.

The retained cohort has 682 ZL records / 5,000 words and 1,575 IT records / 12,676 words. There are 43 and 45 view-specific groups, with a union of 45 physical groups. Original source indices, folds, uncertainty, omissions and page distinctions remain. Actual manuscript first words remain omitted. Target inventories, hand, section and Currier labels are not supplied.

UNIFORM, FITTING and PAGE_UPDATED share the original H_FRESH priors, stocks, class strengths, return offsets and 512-address memory. There are no new fits or parameter searches. Given remaining word count and letters, the normalized sequential planner weights a proposed width by its current profile and the corresponding remaining composition mass. The profile is fixed during that lookahead and recomputed after each emitted word. This is the specified sequential planner; it is not full global conditioning of the original adaptive generator.

On observed history, the common conditional spelling density cancels from each pairwise proper-score contrast. The ledger retains the absolute complete density and checks that cancellation. A forecast win therefore concerns the word-length planner, not newly learned spelling identities. In generation, each law uses its own sampled widths and spellings, so the common body can encounter different histories. Those generated relationship checks remain necessary for an adequacy claim.

The primary comparison is PAGE_UPDATED minus FITTING, in equal-physical-group mean bits per original literal codepoint, including internal spaces. The .005 practical margin, all group deletions and a signed 2,000-draw fixed-fit range determine the formal decision. Comparisons with UNIFORM are required for a winner. Fixed-fit ranges omit refitting, adaptive selection and simulation uncertainty.

E1139 previously qualified an older globally count-and-extent-conditioned CONT route but parked it on audit cost before native sampling. Its exact no-rescue scope remains closed. E2233 uses the later word-frozen H_FRESH body and the explicitly specified sequential planner, with a pre-native history supplement. This is a separate comparison, with no first-test or repaired-E1139 claim.

Each model generates nineteen complete cohorts with its own generated history. All four nonsupplied criteria must pass in both views: unfamiliar-word proportion, within-record exact repeats, distinct one-codepoint-substitution relatives and exact repeats across successive retained records on a page. Width-by-known/unfamiliar opportunity standardization additionally tests whether the remaining near-relative discrepancy is within .002. Empty generated cells retain explicit missing-mass bounds. The observed statistic must satisfy both the frozen nineteen-cohort enclosure and mean-error rules where applicable; these checks are not calibrated significance probabilities.

## Qualification and engineering history

All original failures remain preserved: the source-free forced-count-one fixture, the first final-checker constructor call, and the subsequent tuple bookkeeping error. The final checker adapts those interfaces without changing scientific equations or tolerance. Full invented producer and auditor results and all 5,130 simulated cohorts agree; corrected output-only reconstruction passes. These are software controls, not manuscript evidence or independent samples.

The initial 9,000-second phase budget and the later conditional 12,000-second management proposal were superseded explicitly before native registration. Full invented audit cost was 8,043.556803 seconds; its 1.5 buffer is 12,065.335205 seconds. The installed native cap is 13,500 seconds per phase, with 768 MiB memory, unchanged scientific choices and no new original-source passes. The earlier failed gate is not reported as a pass or as a new user authorization. See experiments/E2233_ENGINEERING_BUDGET_AMENDMENT.md and the readiness report.

On this Windows platform, the requested `longdouble` representation has a 52-bit mantissa. No 80-bit or 128-bit verification claim follows. A separate 70-digit Decimal fallback is qualified; use and actual numerical differences will be reported at closure. Qualified EOS, fresh-class, positive-complement and group-inference helpers are reused and their agreement is not wholly independent implementation evidence.

## Verified forecasts

The formal practical-band verdict concerns PAGE_UPDATED versus FITTING only. Both beat UNIFORM in both views. It does not mean all three length planners are equivalent. The full numerical panels are in data/metadata/E2233_numeric_summary.json.

| Contrast, bits/original codepoint | ZL mean; range; decision | IT mean; range; decision |
| --- | --- | --- |

| PAGE_FITTING | +0.001630498; [+0.000437732, +0.002935559]; EQUIVALENT | +0.000987198; [-0.000178851, +0.002260595]; EQUIVALENT |
| PAGE_UNIFORM | +0.110632685; [+0.103316987, +0.118314663]; POSITIVE | +0.110217344; [+0.104652191, +0.116173657]; POSITIVE |
| FITTING_UNIFORM | +0.109002187; [+0.101644444, +0.115752194]; POSITIVE | +0.109230147; [+0.103825988, +0.114693670]; POSITIVE |

PAGE-FITTING deletion ranges are [.001264171,.001788698] ZL and [.000666949,.001188356] IT, also inside the practical band. The ZL range is positive but wholly below .005; positive sign and practical equivalence coexist. No predictive winner is established under the registered rule.

## Joint generation and opportunity control

Numbers below are generated means followed by the frozen individual verdict. Relationship rates are per 1,000 respective pair opportunities; unfamiliar figures are proportions. Word count is supplied and passes identically, so it contributes no adequacy evidence.

| Rule / reading | Unfamiliar | Within exact /1,000 | Distinct relative /1,000 | Adjacent exact /1,000 | Joint |
| --- | --- | --- | --- | --- | --- |
| UNIFORM / ZL_EVA | 0.372012 / FAIL | 15.546083 / FAIL | 28.733044 / FAIL | 17.413281 / FAIL | FAIL |
| UNIFORM / IT_EVA | 0.312108 / FAIL | 17.266301 / FAIL | 31.413680 / FAIL | 18.633533 / FAIL | FAIL |
| FITTING / ZL_EVA | 0.343129 / PASS | 7.301221 / PASS | 10.234255 / FAIL | 7.453676 / FAIL | FAIL |
| FITTING / IT_EVA | 0.260713 / PASS | 8.190989 / PASS | 11.123946 / FAIL | 8.663069 / PASS | FAIL |
| PAGE_UPDATED / ZL_EVA | 0.337908 / PASS | 8.209102 / PASS | 11.101477 / FAIL | 8.585427 / PASS | FAIL |
| PAGE_UPDATED / IT_EVA | 0.262550 / PASS | 8.635698 / PASS | 11.190264 / FAIL | 8.913665 / PASS | FAIL |

Observed near-relative rates are 19.655157 ZL / 17.847283 IT per 1,000 original within-record pairs. PAGE_UPDATED produces 11.101477 / 11.190264, with nineteen-cohort extrema [8.109758,15.008802] / [9.725594,14.265960]. Both observed values exceed every cohort and both mean gaps exceed .005. FITTING also fails both near checks and the ZL adjacent-repeat mean-error check. UNIFORM fails all four nonsupplied checks in both readings, overproducing raw repeats and relatives.

The width-by-fitting-known/unfamiliar standardization retains the original all-pair denominators while generated width opportunities vary. The following residuals are observed minus the generated conditional rate reweighted to observed opportunities, per 1,000 original pairs. These are empirical counterfactuals, without a causal intervention claim.

| Rule / reading | Adjusted shortage | Fixed-cohort group range | Deletion range | Decision |
| --- | --- | --- | --- | --- |
| UNIFORM / ZL_EVA | 7.658379 | [1.609655, 13.796957] | [5.981563, 9.157880] | POSITIVE |
| UNIFORM / IT_EVA | 7.549326 | [4.027638, 11.802577] | [5.934519, 8.215184] | POSITIVE |
| FITTING / ZL_EVA | 8.212562 | [2.845870, 14.152536] | [6.225882, 9.091399] | POSITIVE |
| FITTING / IT_EVA | 6.114162 | [2.806749, 9.695655] | [5.183993, 6.721122] | POSITIVE |
| PAGE_UPDATED / ZL_EVA | 7.861954 | [2.288712, 14.072201] | [5.990851, 8.857572] | POSITIVE |
| PAGE_UPDATED / IT_EVA | 6.464438 | [3.084878, 10.452673] | [5.304224, 7.053009] | POSITIVE |

All six residual criteria pass POSITIVE under the frozen .002 point/deletion margin and positive lower range rule. Every point and resample missing-mass bound has zero width. For PAGE_UPDATED, the point mixture term is only .691726 / .192582 per 1,000 pairs versus raw shortages of 8.553681 / 6.657019. A deficit remains within the width/familiarity cells. UNIFORM instead has raw excesses of 9.077887 / 13.566397, but adjusted shortages of 7.658379 / 7.549326: its large opportunity-mixture difference changes the sign. This is an accounting explanation of those simulations, not evidence of an actual historical intervention.

Descriptive PAGE_UPDATED residual contributions for known-known, mixed and unfamiliar-unfamiliar pairs are respectively 3.806278 / 1.635116 / 2.420561 in ZL, and 5.769050 / .773759 / −.078371 in IT, per 1,000 original opportunities. These are additive point components, without a new dominance test. The original unfamiliar-unfamiliar census has only eight near pairs in each reading; the ZL component does not establish a robust productive-unfamiliar mechanism.

E2230 and E2231 retain their own original fixed-width and page-inventory decisions. Their numbers and these new-cohort numbers are not a paired causal estimate of removing a supplied scaffold. E2232's empirical whole-word experts remain predictive improvements without adequate joint generation.

## Reproduction and closure

Native producer: 2,380.244589 seconds, sampled peak 189,652,992 bytes. Native auditor: 6,181.460662 seconds, peak 151,531,520 bytes; all 5,016 cohort texts, hashes and integer counts agree, maximum numeric difference 1.818989404e−12. Final reconstruction: 148.157282 seconds, peak 143,958,016 bytes, PASS across ten model definitions, 17,676 forecast words, 2,257 records and 5,016 generated cohorts, maximum difference 2.557953849e−13. It reconstructs width planners, return odds, forecasts, deletion-bucket pair counts, opportunity inference and decisions from new outputs. Native Decimal fallbacks and positive-complement helper calls are both zero. Shared EOS, prior, fresh-class and group-inference helpers remain disclosed; this is computational verification, not another manuscript witness. Eighty-four regressions passed before the unchanged scientific freeze.

Each generation phase saved 6,382,860 uncompressed bytes. All installed time, memory and package limits held. Native failures and technical recoveries are zero. The original owned fixture and two failed checker invocations, original failed budget gate, superseded conditional engineering proposal, amended qualification and source-history supplements remain preserved with their original identities. The original invocation is not relabeled successful. The owned full-volume test is not an exact worst-case shape certificate.


E2233 is CLOSED. Unused native technical/output recoveries are retired; current native/rehearsal/verifier entrypoints and automatic source, profile, rate, model, cohort, seed and subgroup extensions are closed. Pure helpers remain available for genuinely new separately frozen purposes. No result meets the certified intermediate-breakthrough or decipherment standard, and no language or meaning is established. The useful progress is a verified conditional inadequacy and a practical comparison among explicit width rules. Goal remains ACTIVE; latest official allowance at closure is weekly 84% used / 16% remaining, with five-hour core unavailable, continuing toward the user's 1% stop.

Integrity | Exposure | Closure | [Prior-answer check for next selection](../experiments/20261121_PRODUCTIVE_COMPONENT_PRIOR_SUPPLEMENT.md)
