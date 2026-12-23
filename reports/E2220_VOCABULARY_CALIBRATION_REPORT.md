# E2220 vocabulary calibration improves rates and leaves joint spelling failure

Outcome VOCABULARY_CALIBRATION_NOT_TRANSPORTED. Producer, auditor and independent reconstruction PASS.

## Plain-language account

We asked whether the spelling model's main difficulty was assigning too little probability to words outside its fitting vocabulary. For each existing fit, a single correction was learned from separate reserve groups. The held groups supplied their original word lengths and counts, and the model generated every character and vocabulary class.

The correction substantially improves unfamiliar-word rates. ZL passes that check. In IT the mean error is inside the permitted two-percentage-point margin, but the observed rate lies just above all nineteen generated rates. The frozen rule therefore classifies vocabulary calibration as failing to transport jointly.

Every repeat and close-relative check still fails in both transcriptions. Exact repeats and adjacent-record repeats fall further below the recorded levels. The correction changes how much probability reaches unfamiliar words, with relative spellings within either class preserved at a given word snapshot.

Unfamiliar-word forecast scores improve and familiar-word scores decline. Overall gains remain unresolved under the frozen criteria. Correcting this vocabulary-probability nuisance supplies an incomplete account of the recorded spelling relationships.

The next research action should compare a materially justified word-dependence or productive-variation mechanism with the best current references. It must retain the current source, margins, failures and uncertainty. No language or meaning is established.

## Primary joint evidence

Equal physical-group rates. Pair rates below are per1000eligible pairs. Original widths/counts/layout are supplied, so the word-count equality is integrity evidence.

| Witness and check | Observed | CALIBRATED mean | Nineteen-cohort range | Frozen decision |
| --- | --- | --- | --- | --- |
| ZL unfamiliar fraction | .331318956 | .326807616 | [.303445857,.346499891] | PASS |
| IT unfamiliar fraction | .255195495 | .244609690 | [.236268073,.254808919] | FAIL envelope |
| ZL within-record exact/1000 | 9.275905 | 7.191176 | [4.842925,14.948296] | FAIL mean margin |
| IT within-record exact/1000 | 9.842565 | 7.429347 | [5.154588,10.433341] | FAIL mean margin |
| ZL distinct one-sign relatives/1000 | 19.655157 | 10.651322 | [7.409916,16.904375] | FAIL |
| IT distinct one-sign relatives/1000 | 17.847283 | 12.024832 | [9.666261,14.908986] | FAIL |
| ZL adjacent-record exact/1000 | 9.723819 | 6.184690 | [4.295697,8.456920] | FAIL |
| IT adjacent-record exact/1000 | 10.380627 | 6.949581 | [5.746107,8.663910] | FAIL |

IT's unfamiliar mean shortage is.010585805, inside.02. Its observed rate exceeds the largest cohort by.000386576. No additional draw or altered boundary is used. Both within-record exact means miss the.002margin despite the observed values lying inside their cohort envelopes. All four relative/adjacent observed rates exceed every new cohort.

The original FRESH unfamiliar means were.254913ZL/.208529IT. Its distinct-relative means were12.582872/11.768703per1000. Current calibration improves unfamiliarity and lowers ZL's already inadequate relative density. The original FRESH/COPY joint failures remain as fixed reference evidence.

All682ZL/1575ITrecords and5000/12676words remain, across43/45physical groups. Within-record pair support covers43/45groups and adjacent-record support42/44. Zero-opportunity groups retain the E2217 rate convention. Every original and generated opportunity count and width vector agrees.

## Held-group forecast diagnostics

Complete paid word-density CALIBRATED minus FRESH, equal physical groups. Membership labels define the reported subsets after prediction.

| Witness and cohort | Words | Mean bits/word | Fixed-model95%range | Decision at.005 |
| --- | --- | --- | --- | --- |
| ZL FULL | 5000 | +.019905601 | [−.003655220,.045627250] | OPEN |
| IT FULL | 12676 | +.003530513 | [−.004622786,.011646398] | OPEN |
| ZL unfamiliar | 1452 | +.314231106 | [.236907177,.393181238] | POSITIVE |
| IT unfamiliar | 2877 | +.191556115 | [.140996890,.244410924] | POSITIVE |
| ZL familiar | 3548 | −.146214508 | [−.181167704,−.110648939] | NEGATIVE |
| IT familiar | 9799 | −.061614619 | [−.077814166,−.045373676] | NEGATIVE |

The law's class-conditional spelling ratios are unchanged at a fixed history/width. The unfamiliar-subset gains arise through probability reallocation. They supply no improvement claim for detailed conditional spelling or overall prediction.

Reserve offsets by original held folds0..4 are ZL[.58390160,.72814929,−.00652123,−.01686122,.50590414] and IT[.26702317,.57090996,.00689783,−.00250948,.23043573]. Both signs remain. Every fit has the required reserve support and finite identified optimum. Query refits, clipping, regularization and parameter grids0.

## Descriptive actual/generated-history diagnosis

These components were added in source-free preparation before native freeze and carry no new significance test. O−R=(O−T)+(T−G)+(G−R).

| Witness | O | T actual-history probability | G generated-history probability | R generated unfamiliarity | O−T | T−G | G−R |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ZL | .331318956 | .327591811 | .328388879 | .326807616 | +.003727145 | −.000797068 | +.001581263 |
| IT | .255195495 | .248495858 | .242337913 | .244609690 | +.006699637 | +.006157945 | −.002271777 |

Original FRESH actual-history residuals were+.071203745ZL/+.037593104IT. The reserve correction reduces these descriptive means substantially. The remaining IT realized shortfall combines an actual-history residual and a generated-history contribution, partly offset by its sampling residual. Preserve every signed group and cohort value. This bookkeeping supplies a within-model diagnosis, with historical writing cause unresolved.

## Source, computation and closure

Freeze7ddc23f90f1e1cc5988f1cd2cae34012d700cacc. Sole input results/E2218/producer.json.gz, SHA3ebe87e57ef5e41a55c94acb16d88b3200d39243a08d5023c52f3b1f6d2560ef. Literal role DERIVED_E2217_ALL_TRAIN_FRAMES, new admission/output DERIVED_E2218_ALL_TRAIN_FRAMES. Literal historyUNKNOWN was manually reconciled with E2218 report/receipt/closure and strict TRAIN ancestry/readback.

Producer239.942464s, auditor446.871245s, peak107405312B. Maximum audit difference1.3642420526593924e−12 at an IT familiar-score total. MainSHAsb364e81dca32924826731d87e6a440e50e636b27d900c4f774afb46b5e106fa5/c697b68e393e954ed0601b457c52eebd684e4ad3edeb3333f9628039f226a3e2.

Original ten-tableSHA213d738fcb1f77a44bde84b0ce99f66daaaa08c7219c1b7675ba66613c42efa2 reconstructs byte-exactly. Every original base fit and stock remains. Ten new scalar offsets are the added parameters.

Independent PASS366.849037s rebuilds ten fitting tables,17676reserve and17676query word events/2257records, all1672new complete cohorts and42883exact record-width vectors. Independent literal dense prefix counts, fitting Counters, all offsets, scores, expected probability sums, integer moments and every new replay agree. Maximum independent difference1.364e−12. Original input archive/old table/old generation bodies receive0verification reads. New-output TRAIN text reconstruction is explicit.

Main4078187B, tables5010992B, package13885485B at verification. Full-owned qualification1795130556477649200 and all earlier proofs remain. Native or full-owned failure/recovery0. Both new E2218 admissions close and unused native recovery retires. Raw source versions, separate witnesses, uncertainty, original partials and exact source/execution closures survive. No protected/raw/image/external/historical source or original rule dictionary admission enters this package.

## Interpretation and limits

A single reserve-fitted vocabulary correction removes much of the actual-history unfamiliarity miss and leaves broad word-relationship failure. Its transport criterion fails in IT through the frozen envelope. This restricts the tested correction. Other within-class spelling and dependence models remain candidates.

All widths/counts/layout are supplied and manuscript-first words omitted. Physical wordhood and glyph units remain uncertain. The two transcriptions share manuscript evidence. Adaptive TRAIN, finite nineteen-cohort summaries and fixed-fit resampling omit fitting, selection and additional cohort uncertainty. Neither the score diagnostics nor software agreement establishes meaning.

No certified intermediate breakthrough, adequate complete manuscript generator, recovered physical alphabet, sound system, language preference or semantic reading is established. Cycle7block4 closes. Official core weekly72%used/28%remaining, five-hour core absent. Goal ACTIVE toward1%.

[Protocol](../experiments/E2220_VOCABULARY_CALIBRATION_PROTOCOL.md) | [Diagnostic addendum](../experiments/E2220_GENERATED_EXPECTATION_ADDENDUM.md) | [Readiness](E2220_READINESS_REPORT.md) | [Independent proof](../results/E2220/independent_verification.json)
