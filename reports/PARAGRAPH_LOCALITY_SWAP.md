_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can a spelling in the same paragraph help predict a different word?

18 December 2026 • **A precise test of a narrow page model is possible in principle. The reported counts do not establish useful power or a paragraph effect.** A smooth trend alone gives a six-point advantage even with equal row distances and balanced directions on an invented page. The two prior controls, their outcomes and all manuscript holds remain closed. No new projection, registration or score.

## Which prediction and which null?

Take three binary choices. T is the target. A comes from another line of its paragraph and another masked family. B comes from another paragraph on the same side and has A's exact masked template and opening/end flags. Predict T once by A, once by B. The difference in correct calls is

**g = 1[T=A] − 1[T=B] = (2T−1)(A−B).**

Thus an A/B agreement contributes zero even if both predictions are wrong. With S contributing sheets, nₛ triples on sheet s and dₛ disagreements, use G = Σₛ Σᵢ gₛᵢ/(S nₛ). Use every triple. A sheet with no disagreements still counts. A sheet with no triples has no defined mean. Report attrition separately. This is a symmetric association given selected words, not a forecast made before the later word exists.

**Selection audit.** Original program at 5c794c33c7, [prior provenance and conditions](PARAGRAPH_COLLISION_LIMIT.md), [builder](../tools/build_corpus.py) and [parser](../src/corpus/ivtff.py). The stored eligibility bit is line-analysis eligibility. Conditional on fixed boundaries and flags, changing either plain recorded vowel to the other at an eligible sole bench does not change strict alphabet membership, word number, the qualifying substring or its masked result. The secondary family collapse is unchanged. Sites outside the rule remain absent. Both witnesses' structural states stay fixed. The two editions need matching start/end flags and ordinary roles, but need not have identical prose subtypes. Unusable rows can consume a number without offering tokens.

All family edges, connected components, paragraph thresholds, within-page bag order, target sort keys, role tests and first available predictor choices therefore persist. Induct on the same used-token set after each greedy step. This applies simultaneously to any subset of eligible sites, including other triples' targets. It does not cover retokenization, altered certainty, other signs, post-selection agreement between readings or acceptance of a form conditional on the underlying choice. A masked template discloses context and bench identity. It is not safe to release the matched forms. The [earlier filtering warning](HOMOPHONE_EXCHANGEABILITY_DECISION.md) applies here too.

**Sufficient null.** Given the entire masked layout and counts, the joint law must be invariant under the product of within-side, exact-template, exact-role permutations, or at least under every selected disjoint A/B swap jointly. For example, a uniform allocation within each such stratum conditional on all the stratum counts suffices when the joint allocation is uniform on their product. This allows different rates by stratum. Marginal exchangeability considered separately in each stratum is weaker.

Condition further on the fixed targets and unused choices and each **unordered** predictor pair. Every orientation of each discordant pair lies in the same orbit with identical probability. No site is used twice in a reading, so the swap group acts independently on these bits. The conditional reference is exactly

**G* = Σₛ (2Wₛ−dₛ)/(S nₛ), with independent Wₛ distributed Binomial(dₛ,½).**

Convolve the sheet distributions on a common integer grid. Count the full upper tail including equality for a directional reference. Under this null reusing contexts or paragraphs does not by itself spoil exactness. Conversely, disjoint tokens do not establish the null. With six marginally fair pairs sharing one orientation coin, a unanimous positive occurs half the time but independent swaps give 1/64. With T itself a fair coin and (A,B)=(T,1−T), the predictors look marginally exchangeable yet conditioning on T fixes every win. Conditioning on an oriented predictor count per paragraph, or matching by unmasked resemblance to T, can also destroy the orbit. Shared editorial decisions and selection on other readings need their own symmetry argument. Never multiply the evidence from IT and ZL.

## Tests on invented pages

[Checks](../tools/locality_swap_inventions.py) use no file input. All 128 flips of seven synthetic eligible tokens keep the two greedy triples. A direct connected-component calculation retains the distinction between donor matching and family exclusion. Across all 512 binary three-triple panels split one versus two by sheet, direct swaps including tied pairs reproduce the weighted convolution and valid inclusive tails. Fixing three ones in six donor slots and regrouping by each pair's unordered content also reproduces the conditional law. One sheet with one win and another with two losses and one tie give **+1/6** by sheet but **−1/4** pooled.

For independent choices with rates x,y,z at T,A,B the mean contrast is (2x−1)(y−z). This identifies several different mechanisms.

| Construction | Expected or exact gain |
|---|---:|
| Same predictor rate within matched role, arbitrary independent target rate | 0 |
| Independently sampled paragraph rates .16 or .68, shared by T and A only | +.1352 |
| Opposed paragraph rates .20 and .80 | +.36 |
| Smooth linear drift with symmetric four-row distances, below | +.06 |
| Stationary neighboring dependence, A one step away, B three | +.1640625 |
| Same stationary process at equal two-step distances | 0 |
| Repeated slot rule or synchronized phrase schedule, below | +1 |

The invented side has paragraphs on rows 1–8 and 9–16. Use (T,A,B) on (7,3,11) and (10,14,6), with all six interior, exact donor templates within triples and distinct target families. Set pᵢ=(3+2i)/40 independent of paragraph. Both orientations give +.06 even though there is no jump. The sign of the target's deviation from ½ changes together with the direction of the slope contrast. Alternatively repeat a fixed eight-zero/eight-one phrase independently of the layout flags. It perfectly mimics a step. Or let slot parity alone determine the choice, with T and A in slot two and B in slot three. Matching only the two line-role flags does not prevent this. Matching all three slot positions removes this particular slot effect.

The stationary example reuses the preceding bit with probability ¾ and otherwise draws a fair bit. At separations a,b the contrast is ((¾)^a−(¾)^b)/2. Equal row distances still permit unequal token distances, unequal elapsed writing time and directional effects. Recurrent block vocabulary or an editor's shared convention could survive both time controls. A positive would reject the specified joint allocation law in the direction of local benefit. It would not establish a causal break, production order, language or reading.

## What a negative could exclude

The [reported counts](GC_COMPULSORY_CUTS_AND_PARAGRAPH_SCALE.md) are **472 triples, 64 sides, 30 sheets** and **128 triples, 40 sides, 21 sheets**. No disagreement counts or sheet allocations are assumed. Keep three questions separate.

1. **Finite opportunity.** For the offered comparisons |G| ≤ U = Σₛ dₛ/(S nₛ). This bound is sharp conditional on fixed discordant pairs but free targets. If U is below a predeclared useful gain, even an all-win result cannot attain it on this roster. Today U ranges from zero to one. One discordant site on a sheet of n triples can contribute 1/(S n). Even winning every disagreement on just one sheet can give at most 3.33 or 4.76 points overall. Ties convey zero incremental benefit here and leave benefit on other populations unknown.
2. **Resolution.** With D = Σ dₛ, the smallest attainable positive-direction tail is 2^−D, since all nonzero weights are positive. Thus five disagreements permit a tail below .05 even on a single sheet. Zero disagreements give G=0 and tail one. If one instead had an independent fair direction per nonzero sheet, the analogous count would be nonzero sheets, a different assumption. No number of within-sheet repetitions supplies those directions automatically.
3. **Precision and power.** Under independent conditional signs the null variance is V = Σₛ dₛ/(S² nₛ²). When all pairs disagree, distributing N triples almost evenly minimizes V by convexity. The effective number 1/V falls from 471.6 to 31.0 in IT and 127.7 to 22.0 in ZL if all but one sheet get one triple. These are count-only extremes, not reconstructed sheet layouts. With ties use V and U together. If U>0 the effective count for the normalized discordant contrast is U²/V.

### Illustrations, no adopted threshold

Suppose every pair differs, signs are independent with a common win probability p and the sheet sizes are as even as possible. Then E[G]=2p−1. For each attainable weighted score, sum the products of binomial counts by number of wins. Use the least positive cutoff whose inclusive fair tail is at most .05. Invert the lower tail at an observed G of zero for a one-sided 95% upper limit on the mean. Power and inversion use exact integer masses at rational alternatives, with crossings rounded up to the next .01 percentage point. These are prospective examples, not observed results.

| Layout | Cutoff / null size | Power at +5 / +10 points | Gain for 80% power | Zero score upper limit |
|---|---:|---:|---:|---:|
| IT sizes 8×15, 22×16 | .07611 / .04974 | 28.7% / 70.1% | 11.44 points | 7.59 points |
| ZL sizes 19×6, 2×7 | .14739 / .04785 | 13.5% / 29.6% | 21.98 points | 14.66 points |

These are not universal minima. For example, rare discordance also reduces the maximum achievable gain. Under independent bounded but heterogeneous discordant signs, a conservative 95% upper limit is min(U, G + √(2 V log 20)). Under independent bounded sheet means alone, replace V by 1/S and cap at one for an unconditional future-sheet interpretation with those assumptions. At zero that gives 44.7 and 53.4 points. If **no sheet is positive**, the nonnegative upper bound on the mean can instead be 1−.05^(1/S), or 9.50 and 13.29 points. Indeed each expected sheet gain is at most its probability of being positive. Independence and the arithmetic-geometric mean bound the chance of zero positives. This particular limit is sharp for independent zero/one sheets. Applying it to N trials would require a corresponding trial law and weighting. The 0.63 and 2.31 point illustrations for zero positive iid trials do not follow from the roster. Shared hands, templates and a single historical book do not supply a random sample of independent sheets. Without assumptions about the alternative and sampling there is no unique smallest useful negative. A nonsignificant swap result alone gives no such limit.

## A closer comparison and its cost

For a possible **new** geometry decision, require a continuous run on one side, explicit agreed adjacent paragraphs and no unresolved intervening row or extra break. At T on row i take the two predictor rows i−d and i+d, d positive, exactly one inside and one across the single boundary. Keep the old eligibility, family exclusion, exact masked donor template and flags, and both signed orientations. Use only pre-answer information. Report separately a stricter slot- and token-distance-matched capacity. Paragraph role, slot, passage length, row density and direction should remain visible as possible confounds in aggregate. A one-row distance with explicitly ended and started paragraphs is particularly constrained. If T ends the first paragraph, B must start the next, so A must start the first just one row before T. The reversed case requires A to end the new paragraph just after T. Each implies a two-row T paragraph. This need not hold across an implicit break.

Counting candidate triples independently by direction overstates support. Treat triples as three-token sets. Choose a disjoint packing maximizing balanced orientation counts within sheet, with deterministic outcome-blind tie resolution fixed in advance if ever required. Keep both direction totals, losses, contributing sheets, concentration and sheet omissions. In the tiny check both directions sometimes exist but compete for the **same token**, making balanced capacity zero. In the 16-row example one pair of disjoint opposite orientations is attainable. Endpoints can overlap in line or context even when token-disjoint. IT and ZL need separate censuses and denominators.

The old producer saved only page counts and generated summaries. Its exact greedy choices need not maximize balanced support. Neither the old triples nor their counts bound a different rematching tightly. There is no authorized answer-free source for this calculation now. A future adjudicated custodian would need current exclusions for every role, authenticated source and parsing versions, unique site and sheet keys, explicit start/end, line continuity and slot counts, template equality and precomputed family membership in the original page universe. Dropping intervening templates can split a family. Keep all keyed details, even masked strings and rare equivalence classes, inside custody. The old SQLite function receives raw words before masking. Reusing it would cross the current boundary. Only anonymous support summaries could leave after independent checks. **A/B discordance itself consults concealed choices** and is not an outcome-free census field. No projected support should assume it.

