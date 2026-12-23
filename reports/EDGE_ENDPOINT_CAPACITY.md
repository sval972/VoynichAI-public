# Could including line ends give both spelling tests enough chances?

19 December 2026 · **Close the interior and strict designs at doubled odds. Hold the local design with endpoints.** It still needs at least **39** additional three-segment TRAIN lines in IT even under favorable grouping. The earlier summaries cannot confirm those lines or their intact ends. A separate [inactive proposal](../experiments/EDGE_ENDPOINT_PROPOSAL.md) identifies what is missing.

## Counting before spelling

Use the [disjoint schedule](TWO_SIDED_EDGE_FEASIBILITY.md) on the [masked December population](LOCAL_PAIR_COUNT.md). Original segments are numbered from one. Take 1–2, 3–4 and so on, leaving an odd tail. Require at least three segments. Interior pairs need three certain separators. Grant every possible line edge for this upper bound. SECOND uses the first two segments, LAST the last two when length is even. The right segment defines the role. Even an unreadable slot counts here.

At doubled odds for each additional double mark, [the conditional envelope](EDGE_WIDTH_POWER_BOUND.md) requires at least 52 units of overlap-count variation in either moving bank for 80% joint power. This implies at least 104 pairs. For each opposite vector the joint event is a subset of each one-sided event, so a uniform ceiling survives averaging. Only this alternative and the two inclusive .05 tests are covered. No fourfold substitution.

On the lines already known to have interior opportunities let E count all possible interior starts, D the maximum word-disjoint number and L the line count. Power columns below give upper limits rounded **up**. The first permits any disjoint starts fixed by geometry. The second enforces the numbering above. Neither includes line ends.

| TRAIN | E / D / L | Width ≤ floor(D/2) | Power ≤ | Fixed interiors ≤ | Fixed width ≤ | Power ≤ |
|---|---:|---:|---:|---:|---:|---:|
| IT strict or local |101 / 54 / 13|27|56.63%|47|23|51.18%|
| ZL strict |45 / 24 / 5|12|33.49%|21|10|29.80%|
| ZL local |156 / 84 / 17|42|72.85%|81|40|71.05%|

The published validation interiors are zero, hence zero power from them. They contribute nothing to this proposal. No conclusion about validation endpoints. The earlier E1109 TRAIN bank counted overlapping junctions in a different population. Its counts cannot enlarge these, and E1447 remains closed.

On a strict contributing line with n ≥ 4, e = n−3, d = ceil(e/2). Fixed interior starts begin at 3, giving floor(e/2) = e−d. An even n gives one LAST and contributes one to 2d−e. Sum across strict rows to get E−D interiors, L seconds, 2D−E lasts and D+L pairs. A strict row contributes exactly the same interiors to the local count. Extra ZL local lines therefore supply at most 84−24 = 60 more fixed interiors and two endpoint pairs each. The IT extra interior count is zero.

| Contributing lines only | Interior / SECOND / LAST ceilings | Pairs ≤ | Width ≤ ignoring page splits | Power ≤ | Extra pairs needed for 104 | Extra needed for width 52 |
|---|---:|---:|---:|---:|---:|---:|
| IT either |47 / 13 / 7|67|32|62.75%|37|39|
| ZL strict |21 / 5 / 3|29|13|35.30%|75|77|
| ZL local |81 / 17 / 15|113|55|82.40%|0|0|

These are favorable arithmetic minima for escaping the separate ceilings. They never establish sufficiency. To check sharpness from E,D,L alone, strict invented IT lengths are seven 10s, four 11s and two 13s. Strict ZL lengths are three 12s, an 11 and a 13. On each extra ZL line put two certain gaps, one uncertain, t+2 certain, one or two uncertain to give even length, then two certain. This gives t interior starts from position 5 and both endpoint pairs. Nine lines with t=9 and three with t=10 attain 111 extra starts and 60 fixed interiors. These examples concern the three margins alone, without claiming actual pages, holds, or placement.

For role counts i,s,l, the width is at most floor(i/2)+floor(s/2)+floor(l/2). Strict extra lines with no interior offer can supply only a SECOND on n=3. The [ordinary-line audit](FIXED_SCOPE_PROVENANCE.md) counted **zero** IT rows with a non-certain separator in the enclosing frame. Thus the same reasoning holds even for IT local under stable representation. This is annotation, not evidence of reliable spaces. In IT, 23+3+floor((13+x)/2) reaches 52 at x=39. In strict ZL, 10+1+floor((5+x)/2) needs x=77. Even if IT could gain both endpoint roles on doubtful extra lines, it would still need 38 new pairs since one of 47 interiors is stranded.

## Cross-check from the earlier strict geometry

The [known-stratum table](FIXED_STRING_LOCAL_PROPOSAL.md) gives TRAIN line and word totals and all-split maximum lengths. The containment argument uses the accepted stable coverage assumption. The [current guard](../tools/local_pairs/pair_counter.py) keeps the whole earlier protection and quality intersection for strict lines, with additional denials by number, cross-reader windows and marker checks. The same indexed eligibility and original strict token count enter the [layout](../tools/campaign_development_layout.py), stratum check and [roster](../tools/actual_line_roster.py). On strict lines the parser accepts only ordinary plain segments, so token and slot counts coincide. This containment does not hold for all local lines.

Subtract L strict contributors and their E+3L words. If r lines and s words remain in that older frame with each line at most M words, x three-word lines imply s ≤ 3x+M(r−x). Include even lines since vetoed.

| TRAIN | Earlier lines / words / M | Remaining r / s | x at most | Strict N at most |
|---|---:|---:|---:|---:|
| IT |88 / 683 / 14|75 / 543|46|113|
| ZL |23 / 191 / 13|18 / 131|10|39|

**Strict ZL falls at least 65 pairs short of 104**, or 67 three-word opportunities short of reaching width 52 by role. Width ≤18 gives power ≤43.65%. Even ignoring maximum length, 18 remaining lines would be insufficient. IT's limit does not decide the comparison. Additional non-strict rows can be short too. The 418 earlier ZL quality-only losses mix reasons, and [adjacent-line counts](STAGGERED_LINES_FEASIBILITY.md) omit isolated lines. Neither measures endpoint availability. The [paragraph screen](LOCALITY_STRUCTURAL_DECISION.md) required two comparable paragraphs, a different event. There is no surviving-pairs lower guarantee.

## Why a favorable structural answer could still mean zero power

Within each page and role with c potential pairs, either spelling partition after deletions has sizes nᵥ summing to at most c. Each vertex contributes width at most floor(nᵥ/2). Summing gives at most floor(c/2). For assignments with own totals mᵥ the product of C(nᵥ,mᵥ) counts only particular subsets of those c slots, all of size Σmᵥ. Inject them by leaving deleted slots blank. This gives a ceiling of C(c,floor(c/2)). Sum the width ceilings and multiply the assignment ceilings across cells. Empty cells contribute 0 and 1. Fewer than 20 assignments in either bank precludes even one inclusive .05 rejection. Reaching width ceiling 52 already implies a structural assignment ceiling ≥2^52 by choosing one slot per disjoint pair of slots. Neither ceiling counts actual movable marks.

**Ten invented edges**, same page and role. Left center occupies 1–6, right center 1–3 and 7–9. Each has three marks in six slots. All remaining vertices are distinct singletons. Mark right singletons 4 and 10. In case A mark left singletons 7 and 8. In B mark 7 and 10. Each side has five marks and 20 actual assignments. In a center a sole maximizing three-subset exists only with exactly three opposite cues, all matched. With more or fewer, multiple subsets tie. Joint rejection thus requires the shared edges 1–3 to carry identical flags, with two shared matches from the left center's requirement and one from the right center's in A. Impossible. B requires two from each, with three choices.

| Case | Only left rejects | Only right rejects | Both | Neither | Joint power at doubled odds |
|---|---:|---:|---:|---:|---:|
| A |9|9|0|382|0|
| B |6|6|3|385|12/391|

Counts enumerate the 400 labeled possibilities. Power weights each by two to the overlap count. Adding 94 singletons on both sides with fixed matching marks on half gives 104 pairs, structural width ceiling 52 and the same powers. The added constant cancels. One can put the extra edges in even-sized cells. A still allows rejection in each direction separately. Thus even large structural counts cannot certify a joint rejection event.

## When the count survives a flag change

For fixed nonempty roots, optional marks inserted as ordinary characters inside the existing slots leave the separators, page, order and role fixed. A stripped root ending in another y or starting in another q on its respective side forces the mark, so such a vertex is constant. Empty roots remove the original pair without re-pairing or relabeling. This is a conditional representation argument. It requires the same retained units and masks for every allowed reassignment, or a proof of the conditional law after selection.

A minimum spelling length of two on both one-character roots admits only double marks. A reader calling a gap doubtful on double marks instead suppresses them. Merging the opening slots of a five-segment row changes the second pair from interior to last and changes its members. Even a fixed unused tail can encode selection. With three left and three right marks among six lines, a quality convention retaining every line only when its flags agree leaves one of twenty right assignments given the left. The nominal .05 event is then certain conditionally. These examples show why unchanged position counts alone cannot certify exchangeability. Shared transcription choices, missing lines and dependence remain possible. No conditional result by itself would identify causation.

[Arithmetic and attainable margins](../tools/invented_endpoint_capacity.py) · [Independent slot, partition and joint checks](../tools/invented_edge_cells.py). Run both with local Python `-I -B -S`. No real positions, memberships, validation data or hidden result used.
