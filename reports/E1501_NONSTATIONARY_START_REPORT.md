# E1501 — A special tail start does not close the orientation gap

5 November2026, cycle86blocks3–5. UNRESOLVED, AUDIT_PASS.
Freeze fe4dbb0827a3c85988f08b51c2c74c86351065a0 before all native input.

## Plain-language explanation

**Question.** Could a special initial word create the observed orientation,
without continuing directed transitions?

**Approach.** Fit one distribution for the first scored word, then give that
same distribution to directed and reversible models. Compare both with the
stationary reversible control. The actual first manuscript word remains
hidden; the changed start concerns the next word in the existing scored tail.
Predict complete words and generate all tails on excluded TRAIN groups.

**Finding.** No model wins the joint forecast or generation comparison. The
fitted reversible-start model produces much less current than observed in
both witnesses; the directed-start version still produces too much in mean.
The specified boundary-start alternative does not resolve the orientation gap.

**Limitations.** Reversible transitions can produce current from other
nonstationary starts, as the source-free example demonstrates. This result
does not reject all boundary, position, line-specific or nonsemantic accounts.
Related adaptive TRAIN witnesses and literal transcription units remain.
Nothing establishes a language, historical writing rule or meaning.

**Next step.** Park coupling/start-strength menus. At cycle86 review assess
a separate word-formation comparison: learned frequencies over the fixed
source grammar's production choices versus membership-only conditioning.
Keep the known word-order failure explicit rather than proposing an
independent-word model as a complete text explanation.

## Model and whole-word forecasts

Protocol `experiments/E1501_NONSTATIONARY_START_PROTOCOL.md`. The initial
S_z(w)=B_z(w)G_z(q(w),y(w))/M_z(q(w),y(w)); G is the fitting-tail start count
with sixteen B-centered pseudo-starts, and M is B's joint initial-q/final-y
mass. START_DIR/START_REV share S, then use E1500 D/R respectively.
STATIONARY starts B and uses R. Query class, current spelling and length
are absent. Complete length sequences and later nonstationary marginals
are not matched; stationary pair-flow equality is not equality of actual
position-specific flow. Latent-profile posterior changes can affect later
scores even when the transition kernel is unchanged.

Equal-group bits per original literal tail word,2000fixed-fit paired group
resamples. Both witnesses retain all rows; NOVEL is fitting-vocabulary absence.

| Contrast | ZL_EVA | IT_EVA |
| --- | ---: | ---: |
| START_DIR−START_REV, ALL |.006105 [−.001550,.013670]|.007696 [.002213,.013467]|
| START_DIR−START_REV, NOVEL |.003516 [−.010989,.017671]|.006212 [−.002568,.015116]|
| START_REV−STATIONARY, ALL |−.003959 [−.019257,.005780]|.000874 [−.002186,.003938]|
| START_REV−STATIONARY, NOVEL |−.011763 [−.037096,.004642]|−.003356 [−.010435,.003243]|
| START_DIR−STATIONARY, ALL |.002146 [−.015059,.014544]|.008570 [.002856,.014664]|
| START_DIR−STATIONARY, NOVEL |−.008247 [−.039051,.015243]|.002856 [−.008500,.014616]|

None beats both rivals with mean>.01 and positive lower endpoints in both
strata/views. START_REV's initial adjustment is not a robust forecast gain.
The first-word START_DIR/START_REV contrast is zero, as required. Support
passes, with minimum124ZL/265IT fitting starts per class/fold against30required.

## Complete generation

Equal-group39cohort means. Repeats/variants per1000unordered tail pairs,
multi-match tails per1000tails, covariance/current per1000actual junctions.
Current retains the algebraic endpoint chord, not a claimed wrap junction.

| Witness/law | Repeats | Variants | Multi-match tails | y/q covariance | Current |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL observed |9.276|19.655|30.014|29.291|22.704|
| ZL STATIONARY |6.202|11.142|5.040|20.347|1.905|
| ZL START_REV |6.187|11.254|5.114|21.596|2.349|
| ZL START_DIR |6.364|11.297|6.584|38.945|36.341|
| IT observed |9.843|17.847|25.340|28.504|21.118|
| IT STATIONARY |6.134|10.856|7.213|19.555|.867|
| IT START_REV |6.188|11.117|7.172|18.959|.083|
| IT START_DIR |6.121|11.152|7.385|35.198|33.403|

All laws fail jointly. START_REV current envelopes are[-11.673,18.069]ZL/
[-9.147,12.063]IT, below observation in both views. START_DIR current mean
overshoots by13.637/12.286, failing the5tolerance; IT also lies below every
draw (minimum21.751). No new start-strength/flag/position grid rescues this.

STATIONARY's ideal current expectation is0. START_REV need not have zero
expectation; its generated mean near0 is an empirical result of this fitted
start law, not a theorem about all nonstationary reversible chains.

## Verification and closure

Owned finite controls verify normalized S and complete mixtures, common
initial law/score, separate prefix paths, analytic geometric joint masses,
exact joint-flag rejection branches, positive nonstationary R current and
zero stationary expected current. Kernel stationarity checks refer to the
underlying D/R, not all slots of the nonstationary models. Fitting-fold and
query-label isolation plus protected-role refusal pass.

Native audit agrees on all2257lines/17676words/3857novelwords,234cohorthashes,
390complete seed plans and integer group moments, maxdelta1.0251e-13.
Joint mass propagation <=90steps, total error<=5.56e-16, relative tail bound
<=1.89e-15, initial-q relative error<=1.00e-15, table error<=8.44e-15.
S normalizer error<=2.23e-16. Archived rates independently recomputed from
integers; exactly six fresh TRAIN passes consumed and closed. Producer158.07s,
auditor222.16s, approximately17.76MB uncompressed each. No old native phase,
raw/source/image/VAL/FINAL/providerTEST read or original artifact rewrite.

This is a bounded negative model result alongside E1499's positive constraint.
No intermediate-breakthrough standard is met and no broad mechanism is rejected.
