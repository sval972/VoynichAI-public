_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can an ideal reader distinguish two ways to start a word?


**Park this two-way benchmark on the specified frame.** Even knowing both artificial laws exactly, the best level-5% test on the smaller reading has at most **54.18% or 54.38% power**, depending on direction, allowing every noninitial slot in both development splits. The larger reading alone clears 80% even at TRAIN size. No manuscript outcomes entered the calculation.

## Why eight artificial words suffice

Let Q denote the initial mark, O the binary opening after removing it and E the final flag. Encode by optional q, then a/o and b/y for the two flags. The eight words are distinct. E is independent and fair in both laws. Y is the preceding E, including on entry from the supplied first word. Use one law across all roles. The example implements the [two structural predictions](STRIPPED_OPENING_LIMITS.md), without assuming either fitted model actually has these probabilities.

Reference R gives Q probability 1/4 since O is fair and the marked fractions at O=0,1 are 1/20,9/20. Bayes gives P(O=1 | Q=0,1) of 11/30 and 9/10 respectively. Whole-word law W changes Q probability to 3/20 or 7/20 according to Y, preserving R within Q. Hence P(O=1 | Y) is 67/150 or 83/150. For addition A use a fair O,E base, with probability half of using R unchanged. To keep W's conditional marked fraction c at each Y,O, set the other half's mark probability to twice c minus the corresponding R rate.

| Y | O | c | Channel probability |
|---|---|---:|---:|
|0|0|9/332|7/1660|
|0|1|81/268|207/1340|
|1|0|21/268|143/1340|
|1|1|189/332|1143/1660|

All four are feasible. A leaves O fair for either Y. Once the observed history determines Y, the Q given O,Y and E factors cancel in W/A. Each observed sequence with n generated slots and h matches O=Y therefore has ratio

    (83/75)^h (67/75)^(n−h).

The supplied starts and lengths contribute no ratio. At every step, conditional on **all** preceding words and fixed starts, match probability equals p, which is 1/2 under A and 83/150 under W. Repeated conditioning gives independent Bernoulli indicators and a binomial count, even along unbroken lines. This argument does not assume independent word pairs. Unknown starts selected using later matches, shared latent effects or different transition laws need their own argument.

## Exact two-direction calculation

For a fixed null budget, moving rejection mass from a lower likelihood ratio to a higher one increases power. Sort whole sequences by the ratio, reverse it when W is null. Ties have identical power per unit of size. Use the largest **inclusive** tail with null mass s ≤ 1/20, then additionally reject at the next count with probability (1/20−s) divided by that count's null mass. The inclusive rule is best among ordinary one-sided count cutoffs. It need not be best among procedures splitting a tie by auxiliary details.

Randomized optimal power cannot decrease with n. A test ignoring the extra independent match is still allowed, and the sorted test dominates it. The script brackets 80% with exact integers, then independently recomputes the boundary masses and tails using binomial coefficients. Inclusive cutoffs need not be monotone.

| Null → alternative | Last failure n, power | First pass n, power | First pass ordinary cutoff, power | Randomization on adjacent count |
|---|---|---|---|---|
| A → W |541, .799757280|542, .800106689|≥291, .791953949|290 with .342138926|
| W → A |540, .799333507|541, .800065429|≤279, .780485020|280 with .796786159|

## What the published sizes permit

The [parser](../src/corpus/ivtff.py) splits the whole cleaned line. The [layout](../tools/campaign_development_layout.py) counts the entire strict array, eligibility check preserves the count and [writer](../tools/actual_line_roster.py) copies it. The [E1112 generator](../tools/run_E1112.py) supplies word zero. Subtract one per line from the [published totals](FIXED_STRING_LOCAL_PROPOSAL.md) on this **different**, limited frame. No roster read or outcome access. Treat all remaining slots as available, without claiming clearance or alignment. Common refers to the same numbered addresses only. The two readings, shared-address subsets, 1/A/herbal subset and alternative alphabets cannot be added as replicates.

Each entry gives the inclusive rejection cutoff on h, then power in percent before and after randomizing. Each direction separately controls 5% under its own null.

| Scope | Words − lines = n | A → W | W → A |
|---|---|---|---|
|TRAIN ZL|191 − 23 = 168|≥96 · 34.77 / 39.67|≤81 · 34.99 / 39.81|
|TRAIN IT|683 − 88 = 595|≥319 · 81.20 / 83.21|≤308 · 81.64 / 83.21|
|TRAIN common ZL|180 − 22 = 158|≥90 · 37.10 / 38.06|≤76 · 34.55 / 38.14|
|TRAIN common IT|181 − 22 = 159|≥91 · 34.48 / 38.16|≤77 · 37.56 / 38.37|
|TRAIN 1/A/H ZL|58 − 10 = 48|≥31 · 12.59 / 18.15|≤20 · 15.62 / 18.21|
|TRAIN 1/A/H IT|210 − 41 = 169|≥96 · 38.03 / 39.78|≤82 · 37.92 / 39.91|
|Both splits ZL|315 − 46 = 269|≥149 · 51.78 / 54.18|≤134 · 50.00 / 54.38|
|Both splits IT|1,154 − 163 = 991|≥522 · 95.67 / 95.73|≤522 · 95.69 / 95.73|
|Both common ZL|298 − 44 = 254|≥141 · 50.32 / 52.21|≤126 · 47.50 / 52.45|
|Both common IT|303 − 44 = 259|≥144 · 49.16 / 52.91|≤129 · 50.00 / 53.00|
|Both 1/A/H ZL|149 − 29 = 120|≥70 · 28.54 / 31.59|≤56 · 26.15 / 31.86|
|Both 1/A/H IT|502 − 97 = 405|≥220 · 67.76 / 69.28|≤207 · 69.03 / 69.41|

Run `python -I -B -S tools/invented_opening_power.py`. Exhaustive enumeration of 9,616 sequences at one to three transitions, both starts and every break/reset choice checks each match vector, full likelihood ratio and fractional size allocation by sorting individual sequence probabilities. The displayed values round exact results. The smaller reading is 273 and 272 transitions short. Even granting all 315 words would leave both short. This rules out uniform 80% performance at this size for a class containing this fixed pair with the stated observations. It says nothing comparable about a larger effect, extra cues or other word laws. The within-line tests impose further conditioning and do not inherit these power figures.
