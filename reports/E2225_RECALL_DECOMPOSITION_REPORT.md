_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2225 recall-event and conditional spelling decomposition

CLOSED / OPEN_OR_MIXED_RECALL_DECOMPOSITION in both native witnesses. The full producer/auditor comparison and independent reconstruction pass. Cycle10block1 complete.

## Plain-language account

The question was why the current copying/editing models lose probability on Voynich words absent from their fitting vocabulary. Such a word can still repeat something seen recently on its page. A model can forecast repeat/new status poorly, or choose poorly among spellings after that status is taken into account.

We split each existing word probability into those two contributions, keeping the same word laws and fitted rates. In both transcriptions the repeat-decision contribution has a larger negative mean than the spelling-identity contribution. The pre-registered test leaves the difference unresolved. The readable-text control has robust gains from both contributions, including selecting a spelling that has yet to appear in the recent cache.

This narrows the quantities an explanation must address. Formal native dominance remains open. The models use supplied typed units, word widths, layout and vocabulary classes. Extensive reused training and correlated representations limit generalization. Language, meaning and certified intermediate-breakthrough criteria remain unmet.

The next action is an opportunity-matched comparison under the current laws, checking donor coverage and baseline probability before attributing the conditional spelling pattern to a manuscript mechanism. Existing E1338/E1339/E1340 matching and E2210/E2209 coverage results must govern that selection.

## Frozen question and information budget

Unfamiliar means outside the fixed fitting stock S. Seen means inside B, the unique earlier same-width unfamiliar words in the unchanged512-retained-address page cache. Every original unfamiliar target contributes to the same group denominator. All original words update page rows and memory after scoring. Record contexts reset and page memory resets retain the original conventions.

For each unchanged law, integrate its unfamiliar-class probability over B before current target characters. TOTAL gain over BASE equals EVENT gain plus IDENTITY gain conditional on observed repeat/new status. IDENTITY equals SEEN_IDENTITY plus NEW_IDENTITY, using zeros on the other branch. SUBSTITUTION integrates all three channels over B, including edits of another donor into B. Empty channels retain their original fallback.

Primary was SUBSTITUTION EVENT_MINUS_IDENTITY in each native witness. The.02bits/unfamiliar-word margin,2000fixed-fit group resamples, all single-group deletions, guard1e-9 and minimum150words/20groups were frozen. Loss dominance required the appropriate negative contribution and matching dominance sign in both witnesses. EXACT and historical pieces were diagnostics. Original TOTAL means, BASE densities, historical component vectors and original tables reproduce within1e-8.

Native fits recover the original positive12-step MAP rates on reserve groups with whole-physical-group weights. Historical rates are reused from E2224. Common finite vocabulary offsets cancel from relative scores and rates, so offset0 suffices. Supplied counts, individual widths, alphabet, retained page/run layout and original first-word omissions persist. New model parameters, rate searches and generation cohorts0.

## Native primary result

Both cohorts meet support. ZL_EVA has1452unfamiliar targets in43physical groups. IT_EVA has2877 in45groups. Units are equal-group bits per original unfamiliar target.

| SUBSTITUTION gain over BASE | ZL_EVA mean | ZL status | IT_EVA mean | IT status |
|---|---|---|---|---|
| TOTAL | −.030102296 | NEGATIVE | −.028068721 | NEGATIVE |
| EVENT | −.019423540 | OPEN | −.022669756 | NEGATIVE |
| IDENTITY | −.010678756 | OPEN | −.005398965 | EQUIVALENT |
| SEEN_IDENTITY | −.000859926 | EQUIVALENT | −.000988125 | EQUIVALENT |
| NEW_IDENTITY | −.009818830 | OPEN | −.004410840 | EQUIVALENT |
| EVENT_MINUS_IDENTITY | −.008744784 | OPEN | −.017270791 | OPEN |

The primary ZL range is[−.030524421,.012692842], deletion[−.014491784,−.003308512]. IT range[−.035523843,.000138799], deletion[−.021019576,−.013227294]. Neither dominance branch passes both witnesses. Keep OPEN_OR_MIXED_RECALL_DECOMPOSITION.

ZL EVENT range[−.033389591,−.002004855] has a mean inside the.02margin. IT EVENT range[−.032416200,−.011480190], deletion maximum−.021337495, meets NEGATIVE. ZL IDENTITY range[−.023363393,.004793381] and NEW_IDENTITY[−.021830237,.004818531] remain OPEN. IT identity ranges fit inside±.02 and meet EQUIVALENT. Both seen-identity pieces meet equivalence.

EXACT retains TOTAL−.020025986 ZL OPEN and−.023169167 IT NEGATIVE. Its EVENT contributions−.019202000 OPEN and−.022204533 NEGATIVE account for nearly all point loss. SEEN_IDENTITY−.000823986/−.000964634 is EQUIVALENT. EXACT NEW_IDENTITY is algebraically zero, with rounding near1e-16. Its dominance diagnostic remains OPEN in both views.

## Readable control


| SUBSTITUTION gain over BASE | Written mean | Status | Expanded mean | Status |
|---|---|---|---|---|
| TOTAL | .356218741 | POSITIVE | .403581583 | POSITIVE |
| EVENT | .215387776 | POSITIVE | .265989061 | POSITIVE |
| IDENTITY | .140830966 | POSITIVE | .137592522 | POSITIVE |
| SEEN_IDENTITY | .021993720 | OPEN | .021817847 | OPEN |
| NEW_IDENTITY | .118837246 | POSITIVE | .115774675 | POSITIVE |
| EVENT_MINUS_IDENTITY | .074556810 | POSITIVE | .128396539 | POSITIVE |

Written NEW_IDENTITY range[.094293458,.145766047], deletion[.113740304,.120163184]. Expanded range[.092827511,.141051290], deletion[.111897550,.117005659]. Both survive the frozen.02rule. A complete account of the readable benefit therefore includes conditional selection of new spellings alongside repeat/new forecasting.

EXACT EVENT+.215505966/+.266396066 is POSITIVE. Its seen-identity+.021993116/+.021817112 is OPEN because deletion minima.017936515/.017566604 fall below.02. NEW_IDENTITY is algebraically zero. The historical root outcome uses the loss-dominance branches and returns OPEN_OR_MIXED. The separately registered component tests above retain their positive findings. Static FREQUENCY equals BASE in unfamiliar class by the existing algebra.

No numerical native-minus-historical effect contrast was selected. Alphabets, fitting stocks, rates, baseline densities, donor opportunities, edition and layout can affect the comparison.

## Repeat calibration diagnostics

These are descriptive equal-group means within each own unfamiliar cohort. They receive no new calibration significance test.

| Native cohort | Observed repeat | BASE prediction | EXACT prediction | SUBSTITUTION prediction |
|---|---|---|---|---|
| ZL_EVA | 1.4982% | 1.2337% | 3.7871% | 3.7853% |
| IT_EVA | 1.2220% | 1.0481% | 3.6753% | 3.7095% |

| Readable cohort | Observed repeat | BASE prediction | EXACT prediction | SUBSTITUTION prediction |
|---|---|---|---|---|
| Written | 3.9325% | .1245% | 7.3950% | 7.4093% |
| Expanded | 4.1462% | .1136% | 8.3098% | 8.3583% |

The trained reuse laws raise the mean repeat forecast in each cohort. Their average forecasts exceed the observed proportions. Their event log-score gains have different signs within the two corpora. Mean calibration and proper log scoring answer different questions, and the original shared fitting rates persist.

## Verification and preserved history

Freeze dee829f2a95f3faed1e4fd5bac9fe7981791571f,556bindings, preflightPASS. Producer COMPLETE140.781458seconds, peak350158848bytes. Auditor AUDIT_PASS286.737795seconds, peak297287680bytes, maximum7.275957614183426e-12 in a reserve objective. Independent PASS76.769094seconds,20prior tables,10native rate fits,23671unfamiliar query targets and1079selected literal donor-edge mass checks. Every cache membership/count, score decomposition, aggregate and assessment is reconstructed from new output. Qualified class algebra and the positive MAP estimator are explicitly reused. Selected edge integration uses literal donors without MutationIndex/ReuseKernel. Native rates use literal address memory.84regressionsPASS6.03seconds.

Main10644969bytes, tables5817637bytes, root package27175835bytes at verification. Every original bound passes. Producer SHAe34ff8be5e1be621e0097e9e6b0e6377a7fe8a9b8ddb30b83ed29d100dd7d4b4. Auditor SHAa06e6ae815d11dcd2d98383cbf72ab225de2cb847dceb6c6f9c2d02cdf0610c1. Both model-table files SHA39e8d2850d559d0633f7eaf8efc545074baaf97c1d4db67aeea9619b47115faf. Original native213d and historical7e15 table identities were reconstructed without old table-body access.

Full owned1795181059440493500 passes with86101targets/888literal-mass checks, producer1203.792265/auditor2413.524617seconds, independent188.526234seconds. Native/full-owned phase failures0. Initial empty-cache diagnostic, tuple-comparator, assertion-helper, duplicate-index768MiB and exclusive-output partials survive in the preparation history. Per-fold immutable-index reuse and lossless compact arrays preserve the calculation. Original bounds persisted throughout. Two preparation blocks ended with full readiness and the six-block CONTINUE review, then this completed native study.

Both exact new E2223/E2224source scopes consumed1producer+1auditor each and are CLOSED. Unused technical and output-only recoveries RETIRED. Native/verifier execution entrypoints and automatic rate/window/class/source/role/subgroup extensions CLOSED. Pure helpers remain reusable under new frozen scopes. All original inputs, checksums, witnesses/forms, characters, folds, first-word omissions, uncertainties, partials, original failures and prior closed scopes survive. Protected/raw/image/external/original-source-archive/old-table/old-generation-body admissions0.

## Interpretation and next decision

The study resolves the numerical partition of the current unfamiliar-word effects. Formal native loss dominance remains unresolved. The readable conditional new-spelling benefit is robust within its frozen scope. Event allocation, reachable donor coverage and spelling selection remain distinct scientific uncertainties.

Select at most3next questions against completed matching/coverage evidence. The strongest next candidate compares current conditional new-word effects under explicit common support for width, donor opportunities and baseline mass, with insufficient support preserved as an outcome. Reconcile E1338/E1339/E1340 and E2210/E2209 before freezing. A new rate or alphabet needs its own substantive premise.

Fixed-fit group ranges omit refitting, adaptive selection and wider book dependence. Native TRAIN is extensively reused, witnesses are correlated, and both readable forms come from one edition. Physical units, unretained source passages, source history and joint complete-generator inadequacy remain open constraints. Certified intermediate-breakthrough, language and meaning criteria remain unmet. Latest official75%weeklyused25%remaining, five-hour core absent. Goal ACTIVE toward1%remaining.
