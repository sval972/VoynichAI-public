# E2232: how long a learned vocabulary preference persists

## Plain-language account

**Question.** The current generators produce too few closely related words. Could this arise because a vocabulary preference should persist across a record or page, instead of being chosen separately for every word?

**Approach.** Learn vocabulary profiles from fitting pages, then compare three rules sharing those profiles and the same initial word probabilities. Reset the preference at every word, keep it within a record, or keep it throughout a page. Assess complete-word predictions and generate nineteen simulated versions of every original training group. Keep the actual record layout and individual word lengths supplied to all rules.

**Findings.** All three rules improve full-word prediction over the baseline in both transcriptions. The primary page-versus-record comparison remains unresolved: the page rule averages 0.013660 and 0.007756 fewer bits of improvement per word in ZL and IT, with uncertainty ranges crossing zero. Neither persistence rule meets the conditions for a winner over the word-reset rule. All three new generators fail the joint generation criteria in both readings. Each produces too few distinct close spelling relatives and too few exact matches across adjacent retained records. These results constrain this particular vocabulary-state explanation without establishing equality of the rules or rejecting vocabulary memory in general.

**Limitations.** The gains concern familiar words: unfamiliar-word probabilities remain exactly equal to baseline by construction. The mixture rates were optimized for the word-reset rule and shared unchanged with the two persistence rules; those two were not optimized separately. Fitting-page vocabularies supply substantial empirical capacity. Actual word lengths, counts, record layout and page identity remain supplied. Extensively reused TRAIN and related readings provide no pristine confirmation, language identification, intended reading or meaning.

**Next step.** Check whether the individual word-length scaffold contributes to the remaining relationship deficit. A prospective comparison can retain the stronger H_FRESH spelling rule, supply only record extent and word count, and contrast uniform, fitting-spelling and page-updated length planners. This is a candidate requiring the next bounded decision packet and feasibility checks; it is not an authorized rerun of the closed endogenous-width studies.

## Frozen comparison and information budget

The protocol is experiments/E2232_VOCABULARY_STATE_PROTOCOL.md, decision experiments/20261120_VOCAB_STATE_DECISION.md. Original freeze 12f06cc4a0ed932fdc686dcd0c1e3b9855cd6581 binds 729 files. The platform-recovery note adds four integrity bindings without changing the scientific code, sources, models, thresholds, seeds or cohorts. All bindings, source checksums, output checksums and original partials passed closure integrity checks.

The complete original 682 ZL / 1,575 IT records contain 5,000 / 12,676 words in 43 / 45 physical groups. Their union is 45 physical groups; the 88 view/group entries are overlapping readings. Source indices, omissions, uncertainty, folds and page distinctions remain. Actual manuscript first words remain omitted. Neither target page inventory nor hand, section or Currier labels enter prediction.

Each fitting page provides a complete-word frequency expert by width, with a physical-group-balanced prior and fitting-wide fallback for missing widths. WORD_RESET, RECORD and PAGE share the same initial mixture, original productive spelling priors, stocks and class offsets. Their posterior reset schedule differs. Ten positive reserve-fitted alpha scalars use the frozen twelve-update Beta(2,2) MAP procedure for WORD_RESET and are shared by all reset schedules. This finite fit has no global-optimum claim. Unfamiliar-word terms are constant in alpha and remain baseline exactly.

FULL predictions use equal physical-group mean bits per original word, .02 practical margin, every group deletion beyond that margin, and a signed 2,000-draw PCG64 fixed-fit range. Equivalence requires the range and deletions inside both bounds. These ranges omit refitting, simulation and adaptive selection uncertainty. PAGE needs positive PAGE−RECORD, PAGE−WORD and PAGE−BASE in both views to win; RECORD needs negative PAGE−RECORD and positive RECORD−WORD and RECORD−BASE in both. Neither qualifies. Formal root: **OPEN_OR_MIXED_VOCABULARY_STATE**.

Generation supplies word counts and every width. All four nonsupplied criteria must pass in both views: unfamiliar proportion (.02 margin), within-record exact pairs (.002), distinct complete-word one-codepoint-substitution pairs (.005), and exact pairs across successive retained records of the same page (.002). Each observed statistic must fall inside the nineteen-cohort extrema and the cohort mean must be within its margin. These are finite-cohort adequacy checks, without a significance-probability interpretation. All original BASE, H_FRESH and H_SUB cohorts and verdicts remain unchanged.

## Verified forecasts and generation

Complete numerical panels, support, nineteen-cohort ranges and all original reference results are preserved in data/metadata/E2232_numeric_summary.json. The following tables are generated directly from that verified output.

| FULL contrast | ZL mean; range; verdict | IT mean; range; verdict |
| --- | --- | --- |
| PAGE_RECORD | -0.013660; [-0.031959, +0.003714]; OPEN | -0.007756; [-0.022656, +0.006101]; OPEN |
| PAGE_WORD | -0.005332; [-0.038080, +0.029996]; OPEN | -0.010138; [-0.030233, +0.009140]; OPEN |
| RECORD_WORD | +0.008328; [-0.013544, +0.040017]; OPEN | -0.002382; [-0.010843, +0.006853]; EQUIVALENT |
| PAGE_BASE | +0.065143; [+0.018058, +0.117614]; POSITIVE | +0.051716; [+0.018719, +0.084346]; POSITIVE |
| RECORD_BASE | +0.078803; [+0.028483, +0.134742]; POSITIVE | +0.059472; [+0.021080, +0.093864]; POSITIVE |
| WORD_BASE | +0.070475; [+0.026178, +0.117040]; POSITIVE | +0.061854; [+0.028629, +0.095864]; POSITIVE |

| New law / view | Unfamiliar | Within-record exact | Distinct relative | Adjacent exact | Joint |
| --- | --- | --- | --- | --- | --- |
| WORD_RESET / ZL_EVA | 0.332823 / PASS | 0.005415 / FAIL | 0.009938 / FAIL | 0.004775 / FAIL | FAIL |
| WORD_RESET / IT_EVA | 0.251502 / PASS | 0.005467 / FAIL | 0.010943 / FAIL | 0.005360 / FAIL | FAIL |
| RECORD / ZL_EVA | 0.337105 / PASS | 0.007615 / PASS | 0.009584 / FAIL | 0.004891 / FAIL | FAIL |
| RECORD / IT_EVA | 0.251180 / PASS | 0.006737 / FAIL | 0.011373 / FAIL | 0.004992 / FAIL | FAIL |
| PAGE / ZL_EVA | 0.333041 / PASS | 0.007860 / PASS | 0.009147 / FAIL | 0.006339 / FAIL | FAIL |
| PAGE / IT_EVA | 0.252991 / PASS | 0.007018 / FAIL | 0.010376 / FAIL | 0.007373 / FAIL | FAIL |

The FAMILIAR panel has 3,548 / 9,799 words; all new-versus-baseline contrasts are positive in both views. The UNFAMILIAR panel has 1,452 / 2,877 words: every contrast is exactly zero by design. This identity does not constitute learned prediction of unfamiliar spelling.

Exact page-bag decomposition is bundled as a descriptive oracle diagnostic, including the assessed words. It introduces no new attribution verdict. The observed expected page-bag near rates are .0183832783 / .0167758551. New-law inventory and association means remain in the numeric output, and their sum equals each original raw gap. Point component sizes establish neither confirmed dominance nor a historical writing process. E2230 and E2231 retain their original decisions.

## Reproduction, interruption and closure

The original producer was interrupted during a host/tool transition, with no terminal receipt. Its precise termination cause remains uncertain. Fifty-four files survive unchanged, including forty-nine complete group-generation sidecars. Text checkpointing was per completed group; per-cohort progress did not preserve unfinished group texts. The earlier statement implying per-cohort text checkpointing was corrected to the user.

The prospectively permitted single producer technical recovery reran the identical frozen science into results/E2232/recovery1, using a driver that adds durable process records. All forty-nine saved group simulations and the model payload replayed byte-identically; the original progress is an exact prefix. These replays are duplicate evidence. The last unfinished group was regenerated from fixed seeds. The original output root stays honestly incomplete.

Recovery producer: 1,183.535202 seconds, sampled peak 187,224,064 bytes. Auditor: 1,964.972962 seconds, peak 177,332,224 bytes, AUDIT_PASS; maximum numeric difference 7.275957614e−12. Independent reconstruction from new outputs: 122.959497 seconds, peak 107,991,040 bytes, PASS; maximum difference 1.000444172e−11. It checks ten fits, 17,676 forecasts, 2,257 records and 10,032 cohort entries (5,016 new and 5,016 original references), using dense word laws, direct expert-prefix products, deletion buckets and weighted type/page graphs. Established fit, inference and exact-component helpers are reused and disclosed. Original-source admissions during this independent check: zero. Eighty-four scientific regressions passed before the unchanged scientific freeze. All phase memory, time and output caps held.

Two exact derived TRAIN files were admitted: E2231 producer SHA256 e82f703deab22914131546f247c0edc7c6e8ff7e1a8ab58edb93bfed333b3cea and E2228 producer-model SHA256 44fbacd98eaca171ca7c376ef76347155750063d694d8d8fcea658a463e74b19. Whole composite JSON bodies were decoded; the registered projections used frames, old cohorts and original model definitions. Historical return fits were unused. Each source had one interrupted producer admission, one authorized recovery admission and one auditor admission: six total. Bounded source-history misses were manually reconciled with their adaptive TRAIN ancestry and closed scopes. No protected corpus, raw transcription, images, external sources or old ancestor bodies were admitted.

E2232 is CLOSED. The producer recovery is consumed; unused auditor/output recoveries are retired. Current native/rehearsal/verifier executions and automatic source, reset, rate, model, cohort, seed or subgroup extensions are closed. Pure helpers remain available to genuinely new separately frozen purposes. Original failed numerical fixture, owned qualification, partials, source identities and uncertainty remain preserved. No result meets the project's certified intermediate-breakthrough or decipherment standard. Goal remains ACTIVE, latest measured weekly core allowance 80% used / 20% remaining, five-hour core unavailable, continuing toward the user's 1% stopping condition.
