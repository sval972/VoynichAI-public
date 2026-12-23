_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# What opening positions can establish


**Leave both decisions closed.** [F](../E2443_EARLY_DECISION.md) halted before any real identity measurement. [G](../E2444_FRAMES_DECISION.md) missed in both readings. The calculations below use masked positions, previously approved geometry summaries and invented observations only. They do not update ratings. In particular, a first-row difference at fixed rank does not imply a gradient inside that row.

## H1. Which profiles look the same?

For each first-row shape cell containing n sites, let w be the opening's pair weight, including the two enclosing averages. The coefficient of the indicator at position j (from zero) is w(n−1−2j). This counts all later partners positively and all earlier partners negatively. A reused site has one indicator. Two equal indicators yield zero, and the middle of an odd cell always has zero coefficient.

For fixed total m and exchangeable placements within this cell, put the coefficients over common denominator D and write their integer numerators as a. The counting polynomial is the coefficient of u^m in ∏(1+u z^a), divided by choose(n,m). Negative exponents are allowed. The exponent divided by D is the contrast. Multiply these distributions across independently shuffled cells. Arbitrary known totals select one factor per cell. Without the conditional uniform and independence assumptions the product still describes the available placements, with probabilities unspecified.

Exact factors store every m, repeated coefficient vectors and D. [Subset sums](../../tools/opens_moments.py) and full binary enumeration agree, including repeated sites and ties. For demonstration assign m=floor(n/2) in every cell. Check moments of sums by binomial expansion and separately by adding variances and fourth cumulants. Reversal forces both odd moments to zero.

| Reading | Cells n=2,3,4 | Second moment | Fourth moment | Linear | Leading only | Terminal only |
|---|---|---:|---:|---:|---:|---:|
|IT|199,50,6|.01385921|.00055751|.37892|.36838|.36838|
|ZL|97,21,6|.02381566|.00162115|.37664|.36496|.36496|

Last three columns give expectations for separate prevalence laws of mean half in each cell. Linear runs from .70 to .30. Leading assigns .70 then .50−.20/(n−1) elsewhere. Terminal assigns .30 last and .50+.20/(n−1) elsewhere. Reversing and complementing a binary sequence preserves its contrast exactly. Hence the last two profiles can even have the same full distribution under independent indicators. For n≥3 the interior mean minus the mean of the two endpoints has opposite signs, negative for leading and positive for terminal. At n=2 these laws coincide. No such measurement was made on the manuscript.

## H2. How much transfer could be detected?

Forty paired books per strength reuse the fixed G design and thresholds with a separate seed namespace. The strength is the probability of choosing from the row's own half of a shared small stock. A one-character segment cannot distinguish roles. At each strength the sites and pairing are preserved and corresponding addresses share draws. The three strengths reuse the same random numbers. All 199 disruptions per book and gathering deletions were refitted and independently checked by integer comparisons.

| Preference | Mean IT / ZL credit | IT /40 | ZL /40 | Joint /40 | Joint 95% Wilson range |
|---|---|---:|---:|---:|---:|
|.60|.5712 / .5614|18|6|4|.040–.231|
|.75|.7347 / .7177|40|38|38|.835–.986|
|.90|.8965 / .8886|40|40|40|.912–1|

The weakest law exceeds .56 on average in both views yet usually misses the complete screen. The ranges concern finite simulations under these particular laws. [Generation and examples](../../tools/opens_growth.py) · [Exact dependence check](../../tools/opens_copy.py).

* Replicating training counts (a,b) m times gives frame odds (a+.5/m)/(b+.5/m). The common shape adjustment cancels. Equal empirical composition of the replicated corpus need not preserve rankings. (1,0) versus (5,1) changes from 3 versus 11/3 to 5 versus 21/5 when doubled. With fresh independent training pairs containing A and B, let A lead with constant probability .75. Majority order wins, ties get half. Expected held credits for 1,2,3,5,9 training pairs are 5/8, 5/8, 43/64, 715/1024, 190195/262144 by both binomial summation and enumerating complete books. Replication and fresh sampling have different effects.
* Training on just A first and B second gives odds 3 and 1/3. Five additional unmatched B sites on the first row change its odds to 11/3, reversing the same held choice. Duplicating every evaluation pair equally within each opening cancels. Repeating only the winning pair in a two-pair opening changes its mean from 1/2 to 2/3. Opening and sheet weights do not correct such changes inside openings.
* Suppose each reading has a binary success probability .75. Copy the first into the second with probability c and otherwise draw independently. Joint probability .75c+.75²(1−c) is 9/16, 21/32 or 3/4 for c=0,.5,1. The observed marginals alone cannot establish independence.
* Two layouts supply 9 versus 1 opportunities on the two lines, and 1 versus 9 in reverse. Let A prevalence within each layout be .9 or .1 respectively on either row. Expected training counts of A are 8.2 versus 1.8. This can favor A even without a local role effect. Within a held opening, exchangeable draws still earn half in expectation. If the long and short parts themselves select the .9 and .1 distributions, credit for favoring A becomes .9 without a heading mechanism. With two fair binary draws the four combinations give credits 0, .5, .5, 1. Selecting only addresses without the loss gives 2/3. All eligible offers must remain in the comparison.

## H3. How much independent support can remain?

Counts and every omission · [Matching](../../tools/opens_disjoint.py). Use E2431 class sites (all) and the E2433 one-member restriction (one). Both derived from the same class-only mask. No actual frames entered. Match width and within-segment offset in all columns, plus hand, section and variety across openings. Ordinal may mean original segment number restarted on each row, or E2431's cumulative member rank across both rows including ineligible segments. The latter strictly increases, so within an opening the two rows can never share it.

Each entry gives offers / maximum opening-disjoint / maximum sheet-disjoint. The final column requires two different sheets per offer.

| Reading, roster, ordinal | Within one opening | Different openings | Different sheets |
|---|---:|---:|---:|
|IT all, segment|87/75/18|11398/187/33|9206/176/17|
|IT one, segment|87/75/18|11228/186/33|9071/175/17|
|ZL all, segment|41/36/11|3582/101/22|2935/99/15|
|ZL one, segment|41/36/11|3515/101/22|2881/99/15|
|IT all, rank|0/0/0|1827/148/29|1533/138/17|
|IT one, rank|0/0/0|1766/148/29|1483/138/17|
|ZL all, rank|0/0/0|562/72/16|482/71/13|
|ZL one, rank|0/0/0|527/71/16|455/70/13|

Count independently by multiplying within-stratum marginal totals and subtracting within-unit products. For disjointness collapse repeated edges and match the resulting graph, giving a loop its own dummy vertex to consume the unit once. Matching certificates and odd-component bounds agree. Exhaustive selections on all graphs up to four vertices include loops and repeated offers. The two maxima in a cell need not be simultaneous. Shared gatherings or copying could further reduce effective replication.

For one-member segment matches within an opening, deleting the worst gathering leaves minima of 22 openings and 12 sheets IT, 9 and 6 ZL. Deleting a hand instead leaves 21 and 11 IT, 9 and 6 ZL. For one-member segment matches **between sheets** the corresponding minima are 74 and 14 IT, 35 and 12 ZL after gathering deletion, 74 and 6 IT, 35 and 6 ZL after hand deletion. At equal cumulative rank those last two sets of minima fall to 47 and 14 IT, 21 and 10 ZL, then 47 and 6 IT, 21 and 5 ZL. Each minimum is taken separately. A matching third segment with the member at offset one leaves the rest of the line unconstrained. Even equal cumulative rank permits arbitrary numbers of later members and intervening nonmembers. These are ceilings for more restricted comparisons.

## H4. Can geometry independently identify the start?

Mask-only counts · [Geometry check](../../tools/opens_proxies.py). The approved 115-side geometry summary reproduced the E2431 cue counts and E2433 priority categories. Count an opening once if it supplies any pair. Test all three flags jointly before assigning priority. The only nonempty intersection is one red cue with a page top. No multiple red cues among these openings. Blank coverage, ambiguous evidence and a mapped ordinary proxy are separate.

| Roster | Openings | No mapping | Ambiguous | Ordinary | Red alone | Gap alone | Top alone | Red + top | Any cue / sheets |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|IT F|202|62|41|62|5|10|20|2|37/16|
|ZL F|103|29|22|33|4|4|10|1|19/12|
|IT G|266|81|50|88|6|11|28|2|47/18|
|ZL G|147|42|32|57|2|5|9|0|16/9|

Removing one contributing sheet gives the following sharp extrema. For each possible sheet subtract all its rows from both numerator and denominator before dividing.

| Roster | Remaining cue openings | Cue sheets | Share with any cue | Remaining mapped openings |
|---|---:|---:|---:|---:|
|IT F|29–37|15–16|17.06–20.00%|109–140|
|ZL F|15–19|11–12|16.49–20.65%|58–74|
|IT G|38–47|17–18|16.67–19.18%|148–185|
|ZL G|12–16|8–9|9.60–12.21%|82–105|

**Zero independently localized sites are certified by these fields.** If a cue is mandatory, zero through the listed cue count is compatible with these masks. If any mapped row may eventually suffice the analogous cap is the mapped count. No proxy absence excludes a physical start. These rosters overlap. Neither reading supplies an independent image-to-site correspondence.

A check would need a separate side-to-row crosswalk, baseline, direction and origin, verified line breaks, alignment of the first and last eligible member to visible ink with error intervals, and assurance that gaps or missing marks did not hide alternatives. G additionally requires the next row's identity and registration. For an illustrative width bound let letters occupy [1,b], separators [0,.5], and origin error ±1 in the same units. At L preceding letters and s separators a predicted left edge spans [L−1,bL+.5s+1]. A later site at N letters and r separators is guaranteed distinct under independent location errors only when N−1 exceeds bL+.5s+1. With (L,s)=(2,1) and (N,r)=(5,2) the margin is +.5 at b=1 and −1.5 at b=2. Enumerated extremes agree. With a known common origin and common prefix widths the physical separation is at least N−L, but the unknown absolute alignment remains. No manuscript widths were measured.

## H5. Four causes with exactly the same observations

[Artificial books and independent fractions](../../tools/opens_models.py). Each of four gatherings has one sheet with two openings. Surround each row by nonmember tokens. Interior segments have two signs with a common first slot for p or k. Write a,b,c for the remaining sign. In the long opening the rows are aabb and bcc. In the short opening they are ab and bcc. Make every first-row member p except the last, and every other member k. All metadata strata match. Four distinct stories can generate exactly that table.

| Generating explanation | How it produces the example | Independent evidence needed |
|---|---|---|
|Fixed heading vocabulary|Select distinct fixed entries pa, pb in headings and kb, kc elsewhere.|An externally identified recurring item with a stable function irrespective of position.|
|Position variant|The same underlying b takes p before the final first-row slot and k elsewhere.|Evidence that both spellings refer to the same item across breaks whose placement varies for unrelated reasons.|
|Editorial resolution|All focal marks admit p and k. An editor resolves them by row and slot.|Independent position-blind verification of disputed forms and the editor's intervention record.|
|Mixture of hands|One contributor writes headings with p and another writes the remainder with k under one coarse attribution.|Independent within-row attribution fine enough to see a change of contributor.|

These mechanisms specify the same observable record, even with unlimited replications of this example. In particular a common cause of row placement and lexical selection suffices. None of the independent variables in the third column is supplied by the masks.

The first three measures are differences in p/f share. G is credit, where half means no preference. The quantities are artificial expectations or exact descriptive values, without a claim about calibration or threshold passage.

| Artificial record | E2431 | E2433 | F | G |
|---|---:|---:|---:|---:|
|Each of the four constructions above|1/2|1/4|3/4|11/12|
|Fixed repertoire contrast with k everywhere|0|0|0|11/12|
|Pure variant by row, always a, p throughout first row|1|1|0|1/2|
|Editor records k only in first interior slot of first row, otherwise p, always a|0|−3/8|−3/4|1/2|
|Hands alternate by sheet, uniform within sheet, always a|0|0|0|1/2|

Direct pair enumeration respects the published averages. Independently, only long first-row ranks 3 and 4 meet short second-row ranks. Their indicators give one success and one tie in the shared construction. Within each opening only b repeats between rows, yielding differences 1/2 and 0. The early-minus-late means are 3/6 and 1. In every other-gathering fit a outranks b which outranks c. Two of twelve and one of six choices tie, all others win. For constant a all remaining spellings tie. The editor counterexample yields first-minus-second contrasts −1/4 and −1/2, with early-minus-late −3/6 and −1. Uniform hands cancel over both orientations. Thus it matters whether a hand difference is fixed by sheet or occurs within the same coarse attribution.

An editor can also affect the comparison through missingness alone. Duplicate each editor opening with all p/k choices complemented and identical remaining frames. With every division certain, the first three differences cancel. Mark the boundaries around the complementary sites uncertain, retaining them for rank but excluding them from the eligible interiors. The original positive or counterexample row returns exactly. G stays at 11/12 or 1/2 respectively because the replicated stock retains the same strict frame order or complete ties here. These examples concern differential inclusion, without any claim that editors followed this practice.

## Exposure and restart

H used E2431 class masks and exposure bindings, the masked one-member restriction, F/G masked rosters, approved start summaries, aggregate geometry and invented labels. No F identity or further G string was accessed. No picture, protected work, grade or reviewer material was needed. No new ID or active registration. [Previous A–E checkpoint](../space_budget/README.md).

Read-only verification in the project root takes about five seconds.

```powershell
python -I -B tools/check_development_groups_20261220.py
if ($LASTEXITCODE) { throw 'scope' }
python -I -B tools/opens_checkH.py
```

