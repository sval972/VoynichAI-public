# What does matching openings inside a line remove?

19 December 2026. Both conditional reference laws are valid for the corresponding fixed kernels. **Even exact uniformity in both tests can conceal a difference between mechanisms.** A changing schedule within a line can also manufacture a difference without any direct response to the preceding word. There is no verified count of usable swaps. This is a mathematical check on invented lines, separate from [optimal power with known laws](OPENING_POWER.md).

## Two different conditioning sets

Follow the [E1112 protocol](../experiments/E1112_PRODUCTIVE_Q_WORD_PROTOCOL.md), [writer](../tools/run_E1112.py) and [word law](../src/statistics/productive_q_words.py). Use the complete generative distribution before censoring. Supply each line's length and first word. For each other word define Q as an initial q, O as opening with o after removing at most one q, E as ending with y, and Y as the previous E. Parameters may be arbitrary for each line and role but fixed before generation. Given them, use fresh draws with only Y carrying history. Fix every E, so every Y is known even for adjacent exchanges.

**Addition, LOCAL_Q.** Sum over Q at every generated slot. For a line-role cell let R be the unchanged lexical law and B the base law. At fixed Y the summed probability of (O=o,E=e) is

    h(o,e) = [R(O=o,E=e) + B(O=o,E=e)] / 2.

Both channel alternatives have the same O and E and their probabilities sum to one. In particular, the base is nonempty, starts without q and its ending survives prefixing. An unsupported channel form such as a lone q or a repeated initial q occurs only in half RAW. It has O=0 and keeps the actual word's ending, even for an empty stripped form. Its RAW contribution is already in h. A Y-dependent fallback weight would require a new proof.

The line likelihood with E fixed is proportional to the product of h across slots. Summing over Q factorizes because replacing a word with another of the same E leaves the next factor's input unchanged. Within each line × role × E cell fix the O count. This leaves identical probability for every binary placement of the ones. **Do not additionally fix Q here** as the channel can select different opening mixes.

**Whole-word reweighting, RAW_QY.** Fix Q throughout as well. With a_y the mark probability, the factors are

    a_y^q (1−a_y)^(1−q) R(O=o,E=e | Q=q).

The first factors are constant given the vectors. The others give uniform placements on fixing the O totals in each line × role × E × Q cell. Here dropping Q can manufacture an apparent effect. The conditional distributions may depend strongly on E in both tests. Exchanging across E also changes future history in general.

For a cell of size m with k openings, each of its binomial(m,k) placements has the same probability. Zero-probability conditions are undefined and deterministic cells contribute no choice. On a product of these cells every joint placement has the same probability. Mixing over pre-line topics preserves that equality when it holds for every fixed parameter value and the joint selection is invariant. Conditioning on a stripped spelling at every slot would already fix O. Generic cross-fitted predictions, copying between lines or a filter using the changing words do not supply this joint law.

A contrast counting O at Y=1 within the cells has a hypergeometric reference with mean k times the fraction of Y=1. Variation needs both Y states and both O states in at least one cell. Many edges sharing a slot do not make independent observations.

## Checks and limits

Run `python -I -B -S tools/invented_opening_cells.py`. The check expands ten artificial words, including the two exceptions, over all four generated slots after either start (20,000 histories for each generator). It uses unequal ending probabilities by opening, role-specific parameters, exact mass products and both choices of conditioning on each generator. Each five-word line has two interiors. Among conditioned cases with opposing Y and movable O, addition gave equal mass on the two orientations in 32/32 without Q and 0/256 with Q. Reweighting gave 256/256 with Q and 0/32 without. These are exhaustive checks of one example, not rates for any other law.

**Loss even at perfect support.** Write r(0)=1/5 and r(1)=4/5. In both examples draw O given E with probability r(E), unrelated to Q or Y once E is given. Use the eight words in the [benchmark](OPENING_POWER.md). Both conditional tests are exactly uniform.

* Under reweighting let mark rates be 1/4 and 3/4 and P(E=1 | Q)=r(Q). Changing Y changes the ending probability by 3/10 and the marginal opening probability by 9/50. Pure addition cannot do this.
* Under addition let E be fair in both halves. Use reference marking probability r(E) and channel rate r(Y). Among marked words the E=1 probabilities at the two Y values are 5/7 and 8/13. Whole-word reweighting cannot do this. Fixing E removes that evidence too.

**False contrast.** Set the second and two interior endings to 1,0,0. The two interiors now have opposing Y but equal E. Give them the same Q. By fixed position alone let opening probabilities be .9 then .1 with independent draws. Given one opening the Y-aligned orientation has probability 81/82, despite no Y input. Conditioning a fair pair on retaining only that orientation makes the probability one. Conversely two equally weighted schedules with reversed probabilities have an average alignment rate of one half despite strong local departures. A pooled null finding cannot establish independence, particularly with few mobile slots. The critical assumption is stable within-role generation for the entire line, including selection into the analysis.

## How many swaps could exist?

SECOND and LAST are unique within a line of at least three words. Only interiors remain. With L lines and W total words their count is W−3L, giving at most floor((W−3L)/2) disjoint swaps. A sharper bound for overlapping comparisons also respects Y being the previous E. For m interiors enumerate the m+1 endings beginning with SECOND. Write c(y,e) for transition counts. The maximum number of opposite-Y pairs within ending classes is

    sum over e of c(0,e) c(1,e), or sum over e of min(c(0,e),c(1,e)) disjoint.

For that upper envelope choose all Q equal and O=Y. Pairs then differ on O too. The script independently enumerates disjoint edge sets up to five interiors. It maximizes each sum separately by dynamic programming over line lengths, using only [published counts and upper widths](FIXED_STRING_LOCAL_PROPOSAL.md), separately per split before adding ceilings. These relaxations need not be simultaneously attainable across nested subsets. They ignore further holds. Each entry is interiors / upper bound on all mobile pairs / upper bound on disjoint pairs.

| Frame | TRAIN | Both development splits |
|---|---:|---:|
|ZL|122 / 181 / 61|177 / 260 / 88|
|IT|419 / 684 / 209|665 / 1,083 / 332|
|Common addresses ZL|114 / 168 / 57|166 / 244 / 83|
|Common addresses IT|115 / 184 / 57|171 / 274 / 85|
|1/A/H ZL|28 / 33 / 14|62 / 74 / 31|
|1/A/H IT|87 / 114 / 43|211 / 278 / 105|

The earlier, much broader E030 strict TRAIN population is separate. [E1110](E1110_LOCAL_Q_JOINT_REPORT.md) gives 5,000 and 12,676 noninitial slots across 682 and 1,575 lines. Subtracting SECOND and LAST gives 3,636 and 9,526 interiors, at most 1,818 and 4,763 disjoint pairs respectively. No width from the smaller frame applies there. The lower bound from sizes alone is **zero** throughout, for example if E never varies. None of these counts grants independent repetitions or new access.

## What the previous findings actually test

* [E1248 protocol](../experiments/E1248_Q_LINE_MARGIN_PROTOCOL.md) and [report](E1248_Q_LINE_MARGIN_REPORT.md) moved **marks**, holding each stripped base fixed. The graph conditioned on totals by line and by page × exact base × role, eliminating additive log-odds effects of both vertices. Among 4,917/11,766 eligible ZL/IT slots, just 62/163 belonged to 14/17 score-variable components in 8/11 groups. One/eight components exceeded the cap. Observed counts 26/62 exceeded 19.500/51.175 under equal placement, adjusted upper tails .007246/.00003606. Doubled odds beat equal and halved odds there. That is comparative support on admitted components, not calibration of doubling, evidence of attachment or a count of movable openings. O is fixed at each slot under every such assignment. Both word families can favor marking after Y.
* [E1110](E1110_LOCAL_Q_JOINT_REPORT.md) additionally fixed Y within the spelling cells but did not fix line totals. It tested residual within-line q pairs. The four-view corrected criterion failed with only 343/1,357 movable marks. This neither proves a constant topic nor contradicts E1248.
* [E1721](E1721_PAIR_LOCAL_BOUNDARY_REPORT.md) compared whole-word forecasts. [PAIR](../experiments/E1721_PAIR_LOCAL_BOUNDARY_PROTOCOL.md) preserved fresh mass for reversible pairs matching familiarity and internal class, retained the copy component and omitted the SECOND cue. Only 2,392/4,318 and 5,717/11,101 targets qualified for the pair rule. GLOBAL's mean advantages .007398/.009663 bits missed .01 and neither law closed the generated boundary gap. No cell-wise O comparison follows.

**Decision.** Both reference distributions work under the stated history restriction. Even ideal conditional agreement cannot choose the mechanism. No published support certificate or new prediction results from these calculations. All earlier findings and holds stand.
