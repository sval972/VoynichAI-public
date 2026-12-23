# E306: independently checkable historical one-marker open evidence

Independent complete-forward-reference/retention audit PASS; 4/4 registered gates PASS. 4/4 cases complete/0 limited; narrow historical resource readiness **PASS**. This is known-source **BACKGROUND_ONLY**, with approximate binary64 arithmetic and no recovered original word. [Protocol/proof](../experiments/E306_one_marker_open_resource_protocol.md); [validation](../results/E306/v1/validation.json).

## Why this case has an independent complete reference

The source preserves all130codepoints,12,675training word types,50,672weighted training occurrences, properEOS/order-two counts/smoothing and30supplied units, bound8 and background0.001. No rules or learning are included. For one-codepoint markeru, every nonliteral path emits it through a single wildcard action consuming an entire sourceword oflengthk<=8. Thus Z=sum(P_source(length=k)*epsilon/(1+M*k*epsilon)) overk1..8, plus the distinct literal pathP_source(word=u)/(1+M*epsilon) ifu is a source character. Every nonmatching marker contributes to denominatorM; literal/background collisions remain separate paths.

Independent forward Markov transfer retains unconditional length/EOS/survivingmass without dictionary conditioning or length renormalization. A firstletter vector/secondletter matrix/interiortransition tensor supplies allsourcewords' lengthmasses. The reference uses NumPybinary64, and the auditor independently reconstructs originalword counts and transfer via a different contraction; neither imports the reverse decoder/source/producer-reference helper. Allrowspositive/normalized, sourcecounts/snapshot exactlyE269. The complete reference covers alloriginals relevant to this observation, unlike the earlier partialword lowerbounds. This is approximate full-mass agreement, not exact rational or certified global error.

Each length's background numerator yields its selectedunit/consumption moment and opportunitycontext(k,empty mask); literal contributes atlengthone. Exactlyone writingaction perpath. Source-transition moments are not requested. Fourtinycontrols include two artificial sources and both literal-collision/no-literal observations; 2,044 exact originalterms independently qualify the forwardlength/algebraicmoment reference at1e-10log/moment tolerance before historical cases. Large reverse-versus-forward comparisons use frozen1e-8log/moment/1e-9conservation limits. No tolerance changed after outcomes.

## Separately derived operational budget

With no rules, automatonstate is fixed and eachsuffix's firsttwo characters determine its source factors. Allpositivebackground/source paths reach every head for lengths1..8. Prospective actionstates1+A+7A²=118,431;growthstatesA+7A²=118,430. Literalcollision merges at an alreadyexisting head. New130,000action/200,000growth caps follow this specific proof; earlier60,000action failures remain. No formula generalization to longer observations or rules with longspellings.

Fourcases:empty/shortestmarker evidence-only, thenempty/shortestmarker fullmoments, freshsource/model eachcase. Per-case180seconds512MiB/worker900seconds; watches every1,024transitions plus constructor/scoringcompletion, checkpoints everycase. Singleoperations may overshoot and limits remain incomplete, notzero.

| Case | Observation length | Full moments | Outcome | Seconds | Absolute log reference error | Maximum moment error |
|---|---|---|---|---|---|---|
| 0 | 0 | False | COMPLETE | 2.099 | 0.0 | 0.0 |
| 1 | 1 | False | COMPLETE | 45.579 | 1.1546319456101628e-14 | 3.9745984281580604e-14 |
| 2 | 0 | True | COMPLETE | 2.046 | 0.0 | 0.0 |
| 3 | 1 | True | COMPLETE | 79.123 | 1.1546319456101628e-14 | 2.208788707491749e-13 |

4 completed reverse vectors checked against two complete independent historical forwardreferences, including statecounts and length/moment conservation. Worker131.422s, peak133.2MiB; independentnumericalaudit12.107s. Closedguard walltimes133.722/54.031s; no storage event, 34,882 earlierhashes intact. CPUonly/noGPU/Azure/downloads/protected/nativeinput/fitting/publication/contact/reset.

Registered gates:

- all_four_tiny_forward_references_pass_2044_terms: **PASS**.
- all_four_historical_cases_complete_positive: **PASS**.
- both_nonempty_state_predictions_and_full_reference_outputs_pass: **PASS**.
- worker_900seconds_peak1GiB_and_incomplete_not_zero: **PASS**.

## Decision and interpretation

If allgatespass, this first narrowly checkable nonempty historical open-source calculation is ready under the newly declared budget. It does not turn E301/E304 failures into success or establish rule-bearing/longerquery affordability. If anygatefails, preserve the limitedresult and narrowreadinessFAIL. Later experiments must separately address fixedrule automatonstates and independently validate any larger resource/reference decomposition before fitting.

Language, sourcealphabet/literals, marker identities and backgroundfamily are supplied. Originalwords are summed, but no mostprobableword is returned and no unknown rule/language/key/sound is inferred. Voynich remains undeciphered; a usable exact/numerical inference engine is a method milestone, not semantic evidence.

## Plain-language explanation

**Question.** Can the first nonempty historical example finish and agree with a completely different calculation?

**Approach.** Use a case with no spellingrules, compute word-length probabilities forward, compare the reverse method, and set the searchlimit from a mathematical count before running.

**Findings.** 4 of4 casesfinish, 0 remainlimited. Every completedresult is checked against the separate forwardcalculation; the predictednonemptygraph needs118,431states.

**Limitations.** This sums possiblewords without choosing one. The historical language/symbols are supplied, and the simplified case does not include the spellingrules needed for broaderrecovery or unknown Voynich meanings.

**Next step.** If this narrowtestpasses, separately qualify and measure rule-bearing cases; retain allpreviousnegative results and the approximationlimits.
