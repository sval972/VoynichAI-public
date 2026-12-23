# Can the previous ending predict the opening after stripping one mark?

19 December 2026. **The laws differ, but the three flags need not distinguish them.** Reweighting entire words preserves the distribution of the remainder *within each mark class*. Adding an optional mark preserves it *before conditioning on the mark*. Both predictions can hold simultaneously. Either signature alone can arise from a shared topic with no response to the actual previous ending. Neither law automatically satisfies the [doubled-swap limit](JUNCTION_ODDS_ADEQUACY.md).

## Population and conditioning

Follow [E1112](../experiments/E1112_PRODUCTIVE_Q_WORD_PROTOCOL.md), [word probabilities](../src/statistics/productive_q_words.py) and [slot construction](../tools/run_E1112.py) as written. Fix the witness, unit system, fitted parameters, role (second, interior or last) and an outcome-independent opportunity. Let Y indicate the previous y ending, Q a leading q and O an o opening after stripping exactly one leading q if present. O is zero for an empty remainder or one still starting in q. Use unit sequences. Literal EVA o defines one event. A grouped-unit version would require its own declared event and mapping before use. Equal earlier q/y findings do not imply equal O tables.

All statements compare the two possible previous-ending inputs to one fixed transition kernel. At a literal fixed second slot with the first word supplied, Y cannot vary. The second-role contrast needs multiple starts. At later positions sum over generated histories or use the actual previous word for prediction. The models use its ending flag only. No length, base, following word or mark count is supplied in this first comparison. The [generation checks](../src/statistics/productive_q_evaluation.py) and the scoring task differ. These identities are for the proper laws before operational length limits or conditioning on successful completion.

## Exact predictions

Write R for RAW, M = R(Q=1), and R(q,o) for its four flag masses. Lower-case q,o here denote indicator values. Write T_y(q,o) for the conditional table at Y=y. Each row over (q,o) sums to one.

**RAW_QY.** Let a_y be the fitted q rate and u_q = R(O=1 | Q=q). The entire conditional word law within Q is R(word | Q), independently of Y. Thus

    T_y(q,o) = P_y(Q=q) R(O=o | Q=q)
    P_y(O=1) = u_0 + a_y (u_1−u_0)
    ΔO = (a_1−a_0)(u_1−u_0).

The change identity follows from the within-class restrictions. Alone it permits errors in the two classes to cancel. Without prior parameters the two within-Q cross-products must vanish, equivalently O is independent of Y given Q. This characterizes the unrestricted reweighting family on three flags. With a specified R and fitted a_y the actual row values must also match. Empty Q classes do not identify their u_q. If a class occurs under only one Y input there is no within-class comparison there. A zero RAW class cannot be given positive mass by ordinary reweighting.

**LOCAL_Q.** Let B be the canonical base law. For each nonempty base s not starting in q the channel selects a mark with probability t_y(first(s)). The channel has no other preimages. Writing B_o for total base mass of flag o and t̄_yo for the B-weighted mean mark rate in that class gives

    T_y(1,o) = [R(1,o) + B_o t̄_yo]/2
    T_y(0,o) = [R(0,o) + B_o (1−t̄_yo)]/2.

The RAW half stays in both equations. It alone admits lone q and repeated leading q, whose individual masses are unchanged at half RAW. For each o, summing over Q gives [R(O=o)+B_o]/2 independent of Y. In fact the whole stripped sequence, including exceptions, has a fixed marginal. Within each O class the marked rate can change by at most B_o/[R(O=o)+B_o] when defined. Conditioning on Q can change the opening mix. The first-base-unit rule has a single rate for the designated o unit but may combine several rates for O=0. WORD_Q drops Y and RAW has no Y dependence either.

**Exact overlap of the restrictions.** For both Y inputs represented, an unconstrained reweighted table has constant O across Y exactly if either the mark rate stays fixed or the two Q classes have the same opening distribution. With a missing class apply the support caveats above. The half fallback adds a genuine restriction.

* With R fixed and B and channel rates otherwise free, constant O and T_y(q,o) ≥ R(q,o)/2 in every cell are necessary and sufficient at flag level. The residual 2T_y−R is a probability law with common O marginal. Use that marginal for B and the residual marked fractions as channel rates where positive, allowing either base class. In the overlap with RAW_QY sharing R, this requires M/2 ≤ a_y ≤ (1+M)/2, as well as constant O.
* With R unspecified a common half-mass must fit under both rows. This is equivalent to ∑ min(T_0,T_1) ≥ 1/2, or total variation at most 1/2. Scale a common submass to one half and double it for R. Together with constant O this suffices for the relaxed productive architecture. For reweighted rows total variation is exactly |a_1−a_0|. If the models must share R, choose M in [2 max a_y−1, 2 min a_y] intersected with [0,1], with the same conditional openings and support for every used Q class. If both classes occur require 0 < M < 1. For example, rates 0 and 1/2 would force M=0, incompatible with reweighting the same R to produce marked words.
* These weak inequalities allow zeros. E1112's stopped model and smoothing give positive probabilities to all nonempty words on its alphabet via RAW, and interior channel rates for legitimate bases. On two represented opening classes require positive RAW cells and strictly positive residual cells for the free positive construction. A fitted model additionally fixes R, B and all the rates from the same counts. Equality of flags is no certificate of those fits. For fixed R and B, for example, their marginal stripped O probabilities must also coincide with the prescribed [R(O=1)+B_1]/2. With changing a_y the complete laws cannot coincide on every word since lone q has positive RAW mass and changes only under reweighting.

## Swapping assignments after fixing margins

Now condition on the E1109 stripped skeleton, roles, starts, page/base/role totals and the other choices. At a variable slot the two words are s and q+s. Both end identically. Moving a mark from a Y=0 slot to an unmarked Y=1 slot of the same base leaves *all* Y flags unchanged, even at adjacent slots. Starts and number of slots are fixed. Future transition factors cancel, including any fixed immediate successor not itself one of the two changed slots. For fixed parameters, the upward mass ratio is the ratio of the two local marked-to-plain odds at Y=1 and Y=0. A normalizer conditional on the margins cancels.

    RAW_QY     [a_1/(1−a_1)] / [a_0/(1−a_0)]
    LOCAL_Q    L_1(s)/L_0(s)
    L_y(s)   = [R(q+s)+B(s)t_y(first(s))] / [R(s)+B(s)(1−t_y(first(s)))].

Using only the channel odds misses the fallback. RAW and WORD_Q give one. Unsupported forms cannot participate in a reversible exchange. The [previous bound](JUNCTION_ODDS_ADEQUACY.md) applies if the full ratio never exceeds two on the allowed upward edges, including the mass inequality at zeros. It cannot be assumed for the two fitted laws. Folds must be fixed, with the same parameters for both positions. A collection of off-fold forecasts trained on each other's outcomes need not itself define one joint probability law for resampled assignments.

**Even the documented smoothing permits larger ratios.** Invent 200 marked occurrences after y and 200 plain after another ending, all of one canonical base in one fitting role. RAW_QY uses (Nq+20M)/(N+20), hence a_1 ≥ 10/11 and a_0 ≤ 1/11. For LOCAL_Q both pooled rates are 1/2 and its two local rates are 21/22 and 1/22. B(s) ≥ 1/2 from the empirical half and each individual RAW word has mass ≤ 3/4. The ratio is at least [(3/4+21/44)/(3/4+1/44)]² = (27/17)² > 2. This is a possibility within the recipe. No actual fitted rate was consulted.

## Attempted counterexamples and tests

[Exact rational script](../tools/stripped_opening_checks.py), run with `python -I -S -B tools/stripped_opening_checks.py`. No files, native inputs or prior models are loaded.

* For RAW cell masses (3,1,1,3)/8 in binary Q,O order, mark rates 1/4 and 3/4 make O rise from 3/8 to 5/8. The productive example with uniform base classes and channel rates 1/5 and 4/5 holds O at 1/2 and changes within-Q distributions. Whole-word swap ratio 9, all four canonical-base productive ratios above 2. With uniform RAW flag cells, rates 3/8 and 5/8 under reweighting and 1/4 and 3/4 under addition yield **identical** flag tables, even though the two complete laws differ.
* All 27,225 pairs of four-cell rows in eighths, including zeros, agreed with direct enumeration of common half-masses and the overlap criterion. Enumerating all three-step sequences on ten invented words under both inputs and laws recovered the original transitions. Adjacent swaps with every possible successor reproduced the product ratios. The first toy support check failed because splitting off two unsupported words exhausted a third word's mass. The corrected fixture divides that cell equally in three. No empirical computation occurred.
* **Fixing the next word alone did not break the independence restrictions.** It multiplies current masses by a factor depending on the current ending. This can change observed rates and the original coefficients. Within Q the factor is independent of Y under reweighting. Under addition the ending is a function of the stripped remainder (the empty exception has a non-y ending), so even the reweighted remainder distribution is still independent of Y. The tests checked each possible next word. Extra history, outcome-dependent pair selection or feedback from fitting would need a different argument.
* **Selection and pooling can break both.** Retaining independent flags with threefold preference for O=Y makes the two O rates 1/4 and 3/4. This is an invented agreement filter. Pooling two roles or folds with independent flags at rates 1/4 versus 3/4 within class gives O rates 3/8 and 5/8 by Y, with dependence even given Q. Conversely, equal pooling of opposite reweighting slopes gives zero overall change despite nonzero changes in each class.
* **A common cause can mimic either signature.** Choose one of two line topics fairly. Let the previous ending indicate it with probability 3/4. In one system Q independently tracks the topic with probability 3/4 and O tracks Q with probability 3/4. In another draw O fairly and let Q track topic only when O=1, otherwise choose Q fairly. The first satisfies only the lexical independence, the second only the productive independence. Neither reads the previous ending. Copying topic-specific phrases could produce the same dependence.

**Limit.** A zero aggregate can mask cancellation, and a small noisy residual does not establish independence. [Published support](STRIPPED_OPENING_SUPPORT.md) does not determine the needed tables. This is retrospective model algebra, without a new fit, forecast, authorization or decision on the old laws.
