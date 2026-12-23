# E2438 | Which occurrence is divided?

22 December 2026 · Exploratory development · **Retire the forecast.** The exact neighboring-word model assigned substantially worse probabilities to actual divisions than the model using only length and end signs. Both were worse than assigning each alternative half the probability.

[Plan and prior work](leaves/PLAN.md) · Opportunities and matching certificates · Scores, subsets and every omission · Controls

## The comparison

Take a single segment and two contiguous different segments spelling the same letters on different sheets in the same hand, section and variety. Require intact interior neighbors before and after each, keeping all holes. In each reading 128 rows lacked a qualified hand and 29 lacked the variety. Use intact positions even on other uncertain rows. Of 598 IT and 363 ZL offers, 555 and 320 had each constituent and the combined word somewhere off both sheets. Dropping centers with competing seams left 552 and 320, on 33/23 sheets in 12/10 gatherings. Two enumerations agreed.

Every choice gives the proposed seam and the fact that one occurrence is split. For each direction count adjacent intact interior pairs outside both sheets. Estimate a neighbor distribution by length and both end signs, shrinking toward the smoothed overall neighbor distribution, then shrink each spelling toward its shape with the same weight eight. Multiply left and right likelihood ratios for split versus joined, then normalize over the two alternatives. The reader receives no other cut information or position fields. Give each center equal weight, then each offer within it. An independent implementation filtered the banks afresh, checked forecasts and reconstructed both disruptions.

|Reading|Centers / cells|Shape loss|Word loss|Gain in bits|Word credit|Global / sheet shuffle rank|
|---|---:|---:|---:|---:|---:|---:|
|IT|72 / 84|2.273|3.218|−.945|54.03%|1 / 175 of 200|
|ZL|41 / 50|2.361|3.077|−.716|55.97%|1 / 188 of 200|

Fair loss is one bit. Half ties count toward credit. Raw shape / word ties and strict reversals were 86 / 74 / 33 and 56 / 46 / 19. Left-only and right-only gains were −.420/−.716 IT and −.427/−.431 ZL. They do not add because the alternatives are renormalized. All sheet and gathering omissions were negative. Only ZL cleared .55 credit. Both missed +.01 bits.

## Why first place in the shuffle is insufficient

Shuffle the two exterior words together once per distinct site within center and stratum. The global shuffles moved 398–453 of 514 IT sites and 220–252 of 288 ZL sites. Disrupted gains ranged from −2.177 to −1.121 and −2.171 to −.861. A shuffled pair can originate on a fitting sheet. The number of neighbor lookups assigned to OTHER fell from 310/232 to ranges of 128–236/80–191. Restricting shuffles to the same sheet left only 329/186 movable sites, with 210–277/121–158 changed. OTHER totals were 266–335/220–305. Even within a sheet the same occurrence can have different partners and reuse weights. Neither disruption tied observation. A higher rank against one disruption cannot demonstrate positive gain. Even the invented ratios 3/2 versus 1/5 as shape versus word odds yield mean gain half log₂(125/216) over both orientations.

The largest connected components contained 261/150 lines of 420/251. Graph matching with an independent upper certificate left at most 107/61 offers sharing no line. Omitting the largest centers (66/60 offers) left −.938/−.693 bits. Just 19/72 and 11/41 centers gained. Strict gains were −.939/−1.056. Common aligned offers (65 across 17 centers) gave −.543/−.429, same gathering −1.013/−.721, four distinct exterior words −.964/−.599. Outside gathering 20, 159/68 offers on 30/18 centers remained before refitting. Requiring support also outside it left 154/66 on 26/16 centers with −.607/−.417 bits.

The null gave 0/40 calls and a strong cue 40/40 per edition and jointly, with Wilson ranges 0–8.8% and 91.2–100%. One invented cue per occurrence was preserved across reuses. A page position associated with a split 85% of the time could give the identical cue, as could a recurring phrase with one spacing convention used on 85% of its occurrences. This exercises the rule on strong cues only. It cannot establish a lexical function, the writer's intended divisions or independent editorial agreement.

An invented pre-freeze normalization test caught a collision between the counter label and literal e. A disjoint key fixed it before scoring. All fixtures then passed. No prior assessment or rating changes.
