# E316: a computed best word is still highly ambiguous

Independent source/candidate/path and probability-join audit PASS;4/4registered gates PASS. For the fixed shortest-marker control, approximate maximum wordposterior is **5.2248% background-only** and **2.7596% with fixed uniform TOP1rules**. Both select `er`; most model probability belongs to alternatives. These are probabilities conditional on an assumed supplied-source model, not confidence that Voynich uses this language/writingfamily or that a manuscript word means `er`. [Frozen protocol](../experiments/E316_one_marker_ambiguity_protocol.md); [validation](../results/E316/v1/validation.json).

## Source, computations and observations

Unchanged E301globally exposed historical source130Unicode/order2properEOSalpha1/10/30units/bound8/epsilon1/1000. Compare background-only and all10frozenuniformTOP1rules, includingfalse; no sourcefolding, dictionary/original-length conditioning, native/protected input or hidden truth accuracy test. Empty and one-marker order fixed. Exactfixed-rule wordmaximum/mass reused from E311; backgroundwordmaximum uses everylength's exactsource-mode word plus literalexception and exactforward writingq. Independent auditor reconstructs allsourcecounts/probabilities/lengthmaximums and candidatepath masses rather than importing producer source/mode/join helpers.

Numerators are exact greatest wordjointmasses. Denominators are COMPLETE binary64log evidence in E306/E309, independently compared with complete E306/E308forwardreference sums. Join keeps both provenances, stable exactnumerator log and allrounding/display flags without probabilityclamping. Historicalposterior/derived displays are approximate; no globally certified posteriorerror or calibration.64source-free E310/E295 joins use exactmaximum/evidence fractions and unsupported outputs have no conditionalposterior. Fournewfixtures check exactratios/modelerror, unsupportedstate, jointly underflowing numerator/evidence but positive ratio and invalidmass refusal.

| Assumed channel | Model's best word | Approximate best-word probability | Approximate optimal model decision error | Minentropy display, bits | Reciprocal maximum display |
|---|---|---:|---:|---:|---:|
| BACKGROUND_ONLY | `ok` | 5.2248% | 94.7752% | 4.2585 | 19.140 |
| FROZEN_TOP1_UNIFORM | `er` | 2.7596% | 97.2404% | 5.1794 | 36.237 |

Empty uniquely selects empty under bothmodels (conditional probability1). The single-marker result supports the prospectively frozen ambiguity prediction pmax<0.5 in bothchannels. The observed decrease when fixedrules are included was **not** a separate preregistered directionalprediction; it is descriptive. Nonmatching eligible rules can change denominators and relative wordprobabilities even when their unit does not emit this marker. It does not establish which channel is historically correct.

For an EXACT assumed model, no deterministic worddecision has conditional correctness greater than pmax; its optimal modelerror is1-pmax and Shannonwordentropy>=-log2(pmax). The displayed historicalestimates use approximate evidence, so their rounded figures are not rigorous numerical bounds, empirical accuracy measurements or Voynicherror rates. Reciprocalmaximum is an ambiguity display, not a count of actual equallylikely words or a requirednumber of semantic readings.

## Registered checks and interpretation

- all64_exact_tiny_joins_and_four_fixtures_valid: **PASS**.
- all_four_historical_source_mode_and_reference_joins_valid: **PASS**.
- both_nonempty_model_maximum_word_posteriors_below_half: **PASS**.
- operational_300seconds_512MiB: **PASS**.

Producer0.392s/peak63.52MiB; independent math7.324s. Closed actualPID guards2.917/51.840s/no storageevents;35,199 priorhashes intact. CPUonly/no GPU/Azure/download/fit/publication/contact/reset. Diagnostic is independent of E315's evolving numerical outcome and ran after that producer closed.

The operational gains in E311–E315 compute valid model answers; thisdiagnostic shows why they must not be called readings. Information must come from more informative outputs, constraints justified independently of targets, better source/writingmodels or verified anchors. Adding complexity or selecting the top word cannot restore information that the assumed channel lost. Unknownsource/literal-glyph mapping/rulefamily and semanticvalidation remain unresolved.

Next separately qualify a full-output templatebound. Enumerate all possible labelled writing-action templates, maximize sourceprobability under each template's literal/rule/prefix constraints and sum conservative template maxima as a bound on ANY word's summed pathmass. This is an upperbound, not a bestpath decoder or total evidence. Keep current E313/E315 failures/oldcaps; no automatic historical adoption or nativeclaim.

## Plain-language explanation

**Question.** Is a computed best word strongly supported, or just the largest of many small possibilities?

**Approach.** Compare the best word's exact score with the checked total score of allpossible words, keeping the total's numerical approximation explicit.

**Findings.** The bestword has only about5.2% of the model probability withoutfixedrules and2.8% withthem. Finding thatword efficiently therefore does not make the marker readable.

**Limitations.** These numbers describe an assumed historicalmodel with the source and writingrules supplied. They are not measured Voynichtranslation accuracy or confidence about the manuscript's language or meaning.

**Next step.** Improve complete-output search and seek independently justified information that distinguishes alternatives, while preserving this ambiguity.
