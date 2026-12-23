# Explicit word endings improve prediction and leave joint production unresolved

Outcome NO_TESTED_JOINT_GENERATOR. Producer/auditor agreement and independent reconstruction PASS.

## Plain-language account

The question was whether accounting explicitly for word endings and total record length would resolve the failures of the preceding production models. We compared three complete probability models on the same retained training text. ERASED predicts letters and repeatedly chooses a width that fits the remaining record. STOPPED includes the probability of ending each word and conditions the whole width sequence on record length. COPY adds memory of earlier complete words to STOPPED.

STOPPED predicts the observed records substantially better than ERASED in both transcriptions. Most of its advantage comes from the spelling factor that includes word endings. The width construction also contributes positively. COPY adds a small average gain whose frozen decision is open in one transcription and equivalent in the other.

Generation exposes the remaining problem. STOPPED and COPY produce too few unfamiliar words and too few distinct one-sign relatives. Their average word counts move closer to the observed counts, yet the observed values fall outside all nineteen generated-cohort values. Every model fails the joint adequacy panel. COPY reproduces the selected exact-repeat checks in both transcriptions, while its unfamiliar-word predictive safeguard fails.

This comparison shows how strongly the chosen word-ending and extent laws can change the assessment. It supplies a bounded constraint on these explicit generators. The writing process, language and meaning remain unresolved. The result falls below the certified intermediate-breakthrough standard. The next action is the six-block strategy review and selection of a different evidential question.

## Frozen sources and information budget

Freeze dd4c333ac35dc3867f4b2f1bd1dd312f9384559b. One new producer admission and one auditor admission consumed the exact E2211 derived archive SHA2565c1f8b8a522bf817d21e22188a149b108dfbcf5ef0bb94c0fb6a654d2f36a721. Both close with this report. The original input role DERIVED_E2210_ALL_TRAIN_FRAMES and new admission role DERIVED_E2211_ALL_TRAIN_FRAMES remain distinct and documented. An explicit copied-header adapter reuses the ancestral schema validator after checking the literal role.

Separate ZL and IT retain 682/1,575 strict noninitial records, 5,000/12,676 words and 30,141/74,892 original literal positions across 43/45 physical groups. Record length N, layout and omission of the manuscript-first words remain supplied. Initial letters, widths and word counts are predicted.

All laws share concentration-20 page rows frozen during each complete word, followed by observation of all its letters and EOS. Every word, including a record-final word, supplies a model EOS represented by SPACE. Virtual final EOS events preserve the original text and N and stay outside the last-512-literal-address memory. The same three folds fit priors, the next fold calibrates COPY through twelve equal-group Beta(2,2) MAP updates, and the held fold assesses. Source familiarity is classified after forecasts.

ERASED and STOPPED differ in both spelling normalization and width construction. The recorded decomposition separates those probability factors. E2211 additionally differs through within-word updates and fitting-event conventions, so this experiment supplies no single-change causal attribution for that earlier failure.

## Complete-record forecasts

Equal-group bits per original literal position. Positive requires mean and every group deletion greater than .005 and a positive lower endpoint of the fixed-model 2,000 group-resampling range. All support gates pass.

| Contrast | ZL mean [range] | IT mean [range] | Frozen outcome ZL / IT |
| --- | --- | --- | --- |
| STOPPED minus ERASED | +.344197 [.322873, .362184] | +.346544 [.332250, .361668] | POSITIVE / POSITIVE |
| COPY minus STOPPED | +.002602 [−.000472, .006222] | +.001343 [−.000116, .003002] | OPEN / EQUIVALENT |
| COPY minus ERASED | +.346799 [.323916, .365251] | +.347887 [.332917, .362564] | POSITIVE / POSITIVE |

The STOPPED-minus-ERASED spelling components are +.328177/.331905 bits per position, with ranges [.303965,.351101]/[.316037,.346010]. The width components are +.016020/.014639, with ranges [.006872,.025243]/[.008313,.021199]. All four components pass the same positive criterion. The exact saved components sum to each complete contrast.

Unfamiliar support is 1,452/2,877 words in 43/45 groups. STOPPED-minus-ERASED gains +1.652160/+1.597984 bits per complete unfamiliar word, with ranges [1.379329,1.915821]/[1.376504,1.820332], both POSITIVE. COPY-minus-STOPPED is −.015637/−.020036, with ranges [−.031315,.005048]/[−.033056,−.004505], both OPEN under the .02 decision. COPY fails unfamiliar noninferiority in both witnesses because lower ranges and at least one group deletion fall below −.02.

Familiar STOPPED-minus-ERASED gains +2.097379/+2.131301 bits per word, both POSITIVE. COPY-minus-STOPPED familiar gains +.028171/+.017181 remain OPEN. Every negative group and original prediction is preserved.

## Causal joint generation

Nineteen complete cohorts per model and group use each generator's own past. Formatting is guaranteed. The following values are equal-group means.

| Measure | ZL observed | ZL ERASED | ZL STOPPED | ZL COPY | IT observed | IT ERASED | IT STOPPED | IT COPY |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Words per retained record | 6.49894 | 6.84479 | 6.34552 | 6.32875 | 7.26736 | 7.63578 | 7.12979 | 7.13733 |
| Unfamiliar fraction | .331319 | .723295 | .272353 | .272580 | .255195 | .677371 | .219951 | .212090 |
| Within-record exact pairs /1,000 | 9.27591 | 2.51658 | 7.50007 | 9.49381 | 9.84257 | 2.57762 | 7.03298 | 8.90236 |
| Within-record distinct one-sign pairs /1,000 | 19.65516 | 6.35669 | 10.55196 | 10.14481 | 17.84728 | 6.96294 | 10.97810 | 11.07869 |
| Consecutive-record exact pairs /1,000 | 9.72382 | 3.03254 | 7.78892 | 10.10396 | 10.38063 | 2.66853 | 6.72659 | 8.49341 |

ERASED fails all five checks in both views. STOPPED passes both exact-repeat checks in ZL and fails all five in IT. COPY passes both exact-repeat checks in both views. Every law fails word count, unfamiliarity and distinct one-sign relatives.

The STOPPED/COPY mean count errors are within .2, but observed counts lie outside all nineteen cohort extrema, so the frozen count checks fail. Some IT STOPPED repeat/relative extrema contain the observed statistic, while their mean errors exceed the frozen margins. Those checks also fail. Passing one part of a conjunction supplies no joint pass.

The exact expected local-width count excess is +.332435/+.364960, both POSITIVE at the .2 diagnostic margin. The renewal expectations have gaps −.162076/−.134076 with ranges [−.291762,−.037822]/[−.255150,−.014878], both OPEN. They supply no equivalence claim.

Consecutive records mean consecutive retained strict-source records on a page. Omitted source rows can separate them physically. Distinct relatives mean the registered equal-length one-substitution pairs. Transcription word divisions remain assumed.

## Verification and preservation

Native producer337.921760s / auditor476.605428s, peak85,254,144B. Maximum floating audit difference3.638e-12. Categorical outputs, counts and generated strings agree exactly. No native or full-rehearsal failure or rerun occurred.

Producer SHA256e8b4ee7da577f972f0761959a5d627210d2852e009e359bca799e4edca89e4ca. Auditor SHA256e7571268562974da78c9d6b3bef8ee5b669d273d4339c4602c24b8b3d7dd138e. Their fitting-table archives are identical SHA256213d738fcb1f77a44bde84b0ce99f66daaaa08c7219c1b7675ba66613c42efa2.

Independent reconstruction PASS117.471567s on2,257records,17,676words,10fitting tables,10final calibration objectives,5,016generated group cohorts and264preselected first-draw replays. Forward EOS masses, renewal partitions/count moments from word-count convolution and local expected counts from a linear solve agree. Main3,081,505B, tables5,010,992B, package19,156,299B at verification.

Independent readback reconstructs the newly emitted TRAIN text. The receipt's zero original-input-archive reads refers specifically to the old input archive and does not erase that derived-text exposure. Original raw/protected text, images, external sources and original rule dictionaries receive zero new admissions. Both new archive admissions close and unused native recovery retires.

The invented full rehearsal, original cost-estimation version and exact mathematical optimization remain preserved. Source roles, checksums, original frames, omissions, uncertainty and separate witnesses remain intact. These are adaptive TRAIN results with correlated transcriptions. Fixed-model group ranges omit fitting and study-selection uncertainty. Endings and extent were already known confounds, and this result supplies no new physical alphabet, historical copying claim, language evidence or translation.

Official weekly68%used32%remaining, with no five-hour core window shown. Goal ACTIVE toward1%remaining. Cycle3 block6 is complete. Review the portfolio and continue with the next justified cycle.

[Protocol](../experiments/E2212_STOPPED_EXTENT_PROTOCOL.md) | [Independent reconstruction](../results/E2212/independent_verification.json) | [Readiness](E2212_READINESS_REPORT.md)
