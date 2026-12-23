# E2223 coupled vocabulary and record extent

## Plain-language findings

The question was whether a preference for unfamiliar word forms could also fix the model's tendency to generate too many short words. Here unfamiliar means absent from the material used to fit that model. Every model received the retained record's literal length and page layout, then predicted spaces, word counts, individual lengths and letters.

The global correction influenced length choice and reduced the excess word count. It still generated too many words and too few unfamiliar forms in both transcriptions. Applying the correction globally or inside each selected length gave equivalent complete-record forecasts within the frozen margin. The separate renewal length model predicted better than the global correction, while failing all three word-relationship checks. Every complete model failed the joint assessment.

The result preserves a concrete tradeoff. The EOS-driven length models can reproduce exact repeats, one-sign relatives and adjacent-record repeats together, while missing counts and unfamiliarity. The stronger forecast rival reproduces unfamiliarity while missing those relationships. This restricts the three tested production rules. Language, writing mechanism and meaning remain unresolved, and intermediate-breakthrough criteria are unmet.

The next step is a bounded candidate check for a complementary test of the remaining uncertainty. A known-readable calibration of the recent-word model's unfamiliar-word forecast penalty is a candidate. Nearby coefficient or length menus receive no automatic extension from this result.

## Registered information budget and mechanisms

The frozen protocol is experiments/E2223_COUPLED_EXTENT_PROTOCOL.md, commit170f31b237c761e2661521692106bbeeb19ae1b2. The sole new input was E2222producer509cd425ccebcddc3446cd3d232fad0b4a5a7ca0572dcbe913d00249e2281c66, admitted once each for producer and auditor. Literal source history was UNKNOWN and manually reconciled with E2222's report, receipts, closure and TRAIN ancestry. This establishes exposure continuity.

JOINT tilts the raw probability of an unfamiliar complete word before normalizing across every feasible length. CONDITIONAL_ENDO chooses length under raw EOS mass and then applies the old conditional vocabulary correction. CONDITIONAL_RENEWAL uses the original geometrically stopped length renewal conditioned on N, followed by that same conditional correction. All share the fixed original priors, fitting stocks and word-frozen page-adaptive spelling law. Stock membership carries lexical information. There is no pure-character-only interpretation of the calibrated laws.

Ten new global coefficients were learned on the original next-fold reserves. Existing within-width coefficients were retained and independently reconstructed as identity checks. Query fitting0. The complete-record FULL score uses literal codepoints including predicted spaces. Familiar/unfamiliar diagnostics use observed word counts. Original supplied-width scores were used only to check identity, and do not enter a cross-task score comparison.

Eligible source material supplies43ZL groups/682records/5,000words and45IT groups/1,575records/12,676words. FULL denominators are30,141/74,892literal codepoints. All ten reserve fits meet the frozen support and finite-identifiability requirements. Pair support is43/45within-record and42/44adjacent-record groups.

## Complete-record forecasts

Values are JOINT minus the named rival in bits per literal codepoint, with the fixed2,000physical-group resample range. Equal physical-group weighting, fixed fits and original delete-one-group rules apply. The practical margin is.005.

| View | Rival | Mean | Range | Delete-one range | Decision |
|---|---|---|---|---|---|
| ZL | CONDITIONAL_ENDO | −.001147361 | [−.003065132, .000568838] | [−.001415800, −.000541151] | EQUIVALENT |
| IT | CONDITIONAL_ENDO | −.000128801 | [−.000835155, .000543599] | [−.000272027, .000058568] | EQUIVALENT |
| ZL | CONDITIONAL_RENEWAL | −.031585947 | [−.042473802, −.020658049] | [−.033530919, −.029080565] | NEGATIVE |
| IT | CONDITIONAL_RENEWAL | −.026229598 | [−.034917859, −.017619016] | [−.027906766, −.023709568] | NEGATIVE |

The root outcome is OPEN_OR_MIXED_COUPLED_FORECASTS because the two contrasts have different categories. The conditional renewal advantage over JOINT is supported in both witnesses. The global versus endogenous-conditional contrast is within the declared practical margin in both witnesses.

Unfamiliar-word diagnostics favor both rivals over JOINT. JOINT minus CONDITIONAL_ENDO is−.040414197ZL/−.031605553IT bits per unfamiliar word, both NEGATIVE at.02. Against CONDITIONAL_RENEWAL it is−.456895463/−.475058705, both NEGATIVE. Familiar-word contrasts against CONDITIONAL_ENDO are+.015745177OPEN/+.009945544EQUIVALENT. Familiar contrasts against renewal are−.044262365/−.054514681, both OPEN. These differently weighted diagnostics do not add directly to the equal-group FULL estimate.

## Complete generation

Each row gives the equal-group mean over19new cohorts. P and F record the frozen joint-metric check. The observed mean must lie within the cohort minimum/maximum and the mean error must meet its margin. Counts are predicted and enter the joint decision. Relationship columns are per1,000corresponding pair opportunities, recomputed from generated counts.

| View and law | Words/record | Unfamiliar fraction | Within exact | Distinct one-sign relatives | Adjacent exact |
|---|---|---|---|---|---|
| ZL observed | 6.498941 | .331319 | 9.275905 | 19.655157 | 9.723819 |
| ZL JOINT | 6.837646 F | .309161 F | 9.055550 P | 16.331662 P | 9.922885 P |
| ZL CONDITIONAL_ENDO | 7.036073 F | .310750 F | 9.643984 P | 17.294073 P | 9.736451 P |
| ZL CONDITIONAL_RENEWAL | 6.341115 F | .349218 P | 6.389357 F | 10.208866 F | 6.445133 F |
| IT observed | 7.267360 | .255195 | 9.842565 | 17.847283 | 10.380627 |
| IT JOINT | 7.766740 F | .227461 F | 9.745601 P | 17.264753 P | 10.257455 P |
| IT CONDITIONAL_ENDO | 7.874856 F | .226026 F | 10.045241 P | 16.820262 P | 10.328339 P |
| IT CONDITIONAL_RENEWAL | 7.129961 F | .255878 P | 5.820767 F | 10.400486 F | 5.812800 F |

JOINT reduces mean counts by.198428ZL/.108116IT relative to CONDITIONAL_ENDO. Its remaining count errors are+.338704/+.499380, beyond.2, with observed counts below every cohort. Its unfamiliar fraction errors are−.022158/−.027735, beyond.02. The ZL unfamiliar observation lies inside the cohort range [.288446,.343284], but the mean-error check fails. IT lies above every cohort, whose maximum is.237588.

CONDITIONAL_ENDO also fails counts in every cohort. Its ZL unfamiliar mean error.020569 exceeds.02 by.000569, despite envelope coverage. IT unfamiliarity remains below the observed value throughout the envelope. These near-threshold and larger failures retain the same frozen decisions.

CONDITIONAL_RENEWAL's count mean errors−.157826/−.137399 meet.2, but observed counts exceed all19cohorts. Count envelopes are[6.274411,6.397087]/[7.088917,7.221146]. Both count checks therefore fail. Its unfamiliarity passes both witnesses. All six relationship checks fail. ZL adjacent exact includes the observed mean within its envelope but fails the mean-error margin. Remaining relationship failures also miss envelope coverage.

Adequate laws are empty. The joint outcome is NO_TESTED_JOINT_GENERATOR. The full machine results retain every cohort, range, marginal and assessment.

## Coefficients and class/length interaction

The new global coefficients for folds0through4 are[.433709674,.430885925,−.054929020,−.000582692,.482778256]ZL and[.176123851,.298350183,−.005690953,−.019303711,.287140404]IT. Retained conditional coefficients are[.583901604,.728149286,−.006521227,−.016861218,.505904137]ZL and[.267023171,.570909959,.006897827,−.002509480,.230435732]IT. Their normalizers differ, so coefficient magnitude alone does not compare the resulting class probabilities.

A descriptive check averages each group's mean predictions along its actual word history. JOINT/CONDITIONAL_ENDO/CONDITIONAL_RENEWAL before-word unfamiliar probabilities are.324508/.325454/.348565ZL and.244957/.245024/.262981IT. Corresponding expected widths are4.902686/4.767407/5.075716ZL and4.759032/4.690207/4.963573IT. Global coupling lengthens the next-word forecast relative to endogenous conditional correction while leaving these class-probability summaries close. These actual-history diagnostics differ from generated-history averages. No random-denominator unbiased decomposition is claimed.

## Verification, failures and source closure

Native producer2,718.980746seconds, auditor5,423.938696seconds. Peak working sets148,688,896/147,415,040bytes. AUDIT_PASS maximum1.818989e-12 in an IT FULL score sum. All generated strings and integers agree. Producer SHA1afa84472504b14968ee6d05ef4e114fdb3da6beae6f08df70b4bca8bbe2788c, auditor SHA850d8bf8afeae26d3d948d4a3c31d9a0a161bd8c9f02fa873b0c0e62df198e7e. Original tables reconstruct byte-exact to213d738fcb1f77a44bde84b0ce99f66daaaa08c7219c1b7675ba66613c42efa2 without reading old table bodies.

Independent verification PASS takes448.541206seconds. It rebuilds ten fitting tables,17,676reserve events,17,676query words and2,257records with dense prefix counts, forward raw masses and direct stock-path sums. The offset optimizer is explicitly reused. All5,016new group/model cohorts are recounted. It replays264preselected audit samples and rebuilds all assessments. Maximum discrepancy1.818989e-12. Main10,830,886bytes, tables5,010,992bytes, root package24,212,291bytes at verification. All84scientific regressions pass in6.49seconds.

Native/full-owned failures0. Preparation preserves the original and optimized PARK_COST outcomes against the initial7,200second target, one qualified performance revision, and the prospective10,800second capacity decision. Full-shaped rehearsal used three cohorts per law, with a separate small19cohort pipeline. Native inference retained19. The initial small fixture's KeyError2 and corrected Counter fixture remain preserved. A pre-freeze draft allowance correction preserves its original drafts and registration. None changed scientific parameters, comparisons, thresholds or source authority after actual outcomes.

Both new E2222 source admissions are consumed and CLOSED, unused technical recovery RETIRED. Current native/verifier execution entrypoints and automatic coupling/length/rate/cohort/subgroup extensions close with this package. Pure helpers remain reusable under new frozen scopes. Original sources, uncertainties, witnesses, omissions, partials, prior negative results and closed scopes remain preserved. New raw/protected/image/external/historical/original-dictionary and old input/table/generation body admissions0.

The findings use extensively adaptive TRAIN, correlated transcriptions, uncertain typed units, supplied literal N/layout and fixed fitted parameters. The19cohort envelopes and group resample ranges omit fitting and campaign-selection uncertainty. Literal codepoint width does not establish physical glyph segmentation. The result supplies a restricted model comparison and a repeated joint inadequacy. It establishes no language, cipher family or meaning and meets no certified intermediate-breakthrough standard.

Cycle9block1 completes. Goal ACTIVE toward1%remaining. Latest official weekly allowance74%used,26%remaining, five-hour core absent. Continue after the local scientific checkpoint with the next justified bounded decision packet.
