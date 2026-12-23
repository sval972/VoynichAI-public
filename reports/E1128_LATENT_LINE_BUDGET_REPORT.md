# E1128 — The word-event budget wins the fixed line-extent comparison

31October2026. WORD_BUDGET_JOINT_ADVANTAGE; independent budget audit PASS.
Adaptive selected TRAIN,20new budget-mean fits; no new character fit/generation.

## Plain-language explanation

**Question.** Does a model predict complete lines better by planning their amount
of typed glyphs, or their number of space-delimited word events?

**Approach.** Keep the same continuous character/space process. Add one of two
latent budgets, drawn before a line is produced. Both use the same fixed family
of budget distributions and fit one mean from other training leaves. Charge the
probability of the budget itself, so the actual manuscript length/count is still
a prediction rather than a free input. Compare complete line probabilities with
each other and with the unchanged continuous baseline.

**Finding.** The word budget improves full-line prediction by about .30bits/line
over CONT and by .17bits/line over the typed-glyph budget, in both witnesses with
positive fixed ranges. The glyph budget also improves CONT, by about .12–.13bits/
line. The registered word-budget joint rule passes. These are modest gains, not
a fraction of the manuscript read or decoded.

**Why it matters.** Line stopping contains useful structure beyond this local
character process. Among these two equally parameterized versions, budgeting
space-delimited events is the stronger predictive construction. It becomes a
better complete-line baseline for further production tests.

**Limitations.** EVAcodepoint amount is not ink width, and space-delimited events
are not established linguistic words. The family shape is fixed, and conditional
character laws differ when different amounts are planned. This does not identify
a historical writing procedure, prove a language, or reject physical layout.
These are adaptively reused training groups and related witnesses. The new law
has not been tested by free generation or shown to repair the recurrence gap.
No certified novelty or intermediate breakthrough is established.

**Next step.** Test whether line word budgets are independent or share an extent
tendency within the original physical group. Preserve the same one-line budget
distribution in the rivals so that any gain concerns dependence across lines,
not another marginal fit. A physical extent/word-identity observation remains
complementary and requires its own support/source-history review.

## Frozen mechanisms, inputs and probability target

[Protocol](../experiments/E1128_LATENT_LINE_BUDGET_PROTOCOL.md),
[registration](../data/metadata/E1128_preregistration.json),
code freeze,
[decision](../experiments/20261031_CYCLE6_STOPPING_DECISION.md).
E1122derived TRAINidentities/streams/cuts, E1124frozen CONTrows/fullscores and
E1125eligibilitymasses only.2257lines,682ZL/1575IT in43/45physicalgroups and the
unchanged five folds. All original firstwords, glyphs, spaces, endings and counts
are charged. No rawE030/corpuscache, image, VAL, FINAL, providerTEST or old private
pipeline. Existing source audits are reused byhash, not newly repeated bodypasses.

Both budgets draw amount M≥3with X=M-3following fixed negative-binomial shape2:
P(X=x)=(x+1)p²(1-p)^x. Fit only μ=mean(M-3)on otherfoldlines, p=2/(2+μ).
WORDplans Kwordevents; GLYPHplans Ltypedglyphs. Shape/smoothing/context are not
selected. Existing CONTcharacter parameters are unchanged. The20new mean fits
span8.1625–8.4757ZL/8.8563–9.1762ITwords and42.1360–44.7552ZL/44.7300–46.8020IT
typedglyphs; these are fitting-population means, not heldgroup means.

For E={K≥3}, frozen P0=CONT, and amount B=LorK,

  P_B(line|E)=P0(line|E) NB2(B(line)-3)/P0(B(line)|E).

This is a normalized joint law: sample a charged budget, then the corresponding
CONTconditional line. Actual target amounts are used for density evaluation,
not supplied without charge. Every complete-line gain is exactly its budget
logdensity ratio. This study does not improve spelling probabilities once the
chosen amount is fixed, and does not implement a new free-generation sampler.

The old full wordcount marginal sums infinitely many possible glyphstrings via
675state within-word absorption and a25state word-boundary kernel. Glyph-count+
eligibility coefficients sum all alphabetstrings and spacing masks by a forward
recurrence. Neither normalizer receives the target spelling. Finite query arrays
are not renormalized or treated as finite-support generators. Their common E
mass agrees with the original E1125value.

## Results and preserved denominators

Primary unit bits/LINE, mean within physicalgroup then equal groups.2000paired
fixed-score whole-group draws/view, seed1128. Same draws for every contrast;
ranges omit refit/adaptive selection uncertainty. Positive entries below favor
the named budget. WORD must beat GLYPHandCONTby>.05bits/line with lower>0 in
BOTH witnesses. It does.

| Witness | WORD over GLYPH | WORD over CONT | GLYPH over CONT |
| --- | ---: | ---: | ---: |
| ZL | .169966[.093056,.227194] | .302116[.244567,.353070] | .132150[.104081,.165241] |
| IT | .174899[.106862,.224882] | .297520[.205001,.366979] | .122621[.083358,.153250] |

Both budget laws improve CONTunder this target, but the frozen joint winner is
WORD. These are algebraically related, not independent confirmations:
WORDoverGLYPH=WORDoverCONT-GLYPHoverCONT. All groups and negative contributions
remain. WORDoverGLYPHpositive38/43ZL and42/45ITgroups; WORDoverCONTnegative3per
witness; GLYPHoverCONTnegative2ZL/3IT.

| Witness | CONT loss/line | GLYPH loss/line | WORD loss/line | WORD gain/glyph over CONT |
| --- | ---: | ---: | ---: | ---: |
| ZL | 91.590047 | 91.457897 | 91.287930 | .007437 |
| IT | 101.003802 | 100.881181 | 100.706282 | .007487 |

Pooled WORDoverCONT .344930/.362028bits/line; pooled WORDoverGLYPH .211993/.204050.
Equal-group WORDoverGLYPH peroriginalglyph .003290/.004205. These descriptive
perglyph values use their own within-group glyph denominator and are not the
primary .05bits/line margin. Original CONTeligible per-glyph losses match E1125.

## Verification, uncertainty and resources

Six scientific checks qualify exact rational toy infinite-word absorption/count
PMFs, exhaustive tiny glyphstrings/spacemasks against forward/backward coefficients,
NB2two-stage mass/mean, charged full-line identities/no finite-prefix renormalizing,
source/fold/target-fit isolation, symmetric outcomes and paired unit accounting.
Initial/extended tests pass. A later test-helper name-shadow error is preserved
in the original finalqualificationlog and corrected before native; the separate
qualifiedlog passes. No model/protocol/native output was repaired. This fixture
error is not a native producer partial or an addition to CP316's old rollup.

Native independent audit uses forward within-word absorption from separate exact
row equations, log-space word-count evaluation, BACKWARD remaining-glyph
coefficients and exact rational NB2fits/densities.2257line identities,20budgetmeans,
150word-count/710glyph-count coefficients and4000paired draws verified. Maximum
kernel difference1.111e-15, countlogdifference1.422e-14, gain1.990e-13bits.
Absorption takes70–74steps with maximum surviving mass9.219e-16perstart; numerical
conservation meets the frozen bounds. This is mathematical verification under
shared source/representation assumptions, not independent physical testimony.

Production44.95s, audit16.42s,2.18MB before final documentation; original900s/
32MiBcaps unchanged. No native source/support/tolerance repair or dropped target.
Latest measured weekly allowance1%used/99%remaining, secondarynull. No reset,
cloud, contact, publication or push. Exact two-budget comparison CLOSED without
a new shape/unit/seed menu; continue the active Goal with the next justified test.
