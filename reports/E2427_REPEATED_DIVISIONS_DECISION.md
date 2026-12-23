_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2427 | The two editions usually preserve the same local distinction

22 December 2026 · Exploratory development · Closed

**Yes for IT and ZL. Stop before a third comparison.** Take two copies of exactly the same eight letters on different sheets. One has an IT space in the middle, the other does not. In 276 of 530 such pairs ZL definitely made the same distinction. It reversed none, joined both in 38 and left at least one judgment doubtful in 216. These pairs share occurrences. After giving each distinct string the same weight, even the least favorable consistent reading of the doubtful marks gives a difference of **0.608** on a scale from −1 to 1.

The fixed calibration and documentary criteria passed. The separate GC opportunity requirement failed. **Only nine line-disjoint comparisons remain possible without gathering 20**, below ten. Leave those divisions unopened. No alternate mapping, formal test, rating change or inference about the intended words.

[Admission and prior work](../experiments/REPEAT_CUT_ADMISSION.md) · Registration · [Methods lock](../experiments/E2427_LOCK.md) · [GC lock](../experiments/E2427_GC.md) · [Numeric appendix](rc/tables.md)

## What the records permit

The [provenance audit](E2416/recording.md) traces IT 2a through Takahashi and the interlinear, ZL 3b through LZ/EVMT. Both are EVA in IVTFF, with Zandbergen involved in both editions. A period marks a certain separation and a comma marks doubt. Shared editing, the same handwriting and the same surrounding context can all produce agreement. We observed no physical space widths.

Using the pinned indexed reader behind the 47 TRAIN and 27 released VAL groups, pair ordinary lines by side, original number and P class, with IT strict and ZL strict or qualifying under the earlier spacing waiver. Of 2,979 addresses, one lacked a counterpart and 1,046 failed joint quality. Of 1,932 remaining, 306/1,090 strict and 271/842 waived ZL rows differed in letters. Require literal identity across the entire line, with no boundary-count condition. The resulting 1,355 rows include 784 strict and 571 waived, 832 TRAIN and 523 VAL. This selection already uses quality related to spacing. The development splits have no blind credit. Separate exclusion ledger · Approved reader bindings

The IT-only frame had 48,683 centers with four letters each way, 31,095 strings and 22,289 centers on 5,213 strings spanning sheets. Two enumerations agreed. Of 664 sites on 151 strings having opposite IT choices across sheets, 627 actually have such a partner. They include 263 spaces and 364 joins on 459 lines (233 strict and 226 waived), 43 sheets, 16 gatherings and 30 central letter pairs. Of the sites, 392 were TRAIN, 235 VAL, 285 in gathering 20 and 153 in gathering 13. Line lengths at those sites ranged from 12 to 71 letters. The inventory includes the full histograms. Some 173 sites enter more than one pair, up to 71 times. There were 87 pairs of incident windows overlapping within a line. A single string supplies 71 comparisons, while 69 supply one apiece.


## How the comparison works

For each string take each cross-sheet IT space/IT join pair once in that order. Subtract ZL's second value from its first, space 1 and join 0. Average within string and then across strings. Raw counts follow. Each doubtful site is assigned once across all its uses.

| ZL at IT space ↓ / ZL at IT join → | Space | Join | Doubtful |
|---|---:|---:|---:|
| Space | 0 | 276 | 37 |
| Join | 0 | 38 | 4 |
| Doubtful | 0 | 169 | 6 |

Of 263 IT spaces, ZL marked 202 spaces, 14 joins and 47 doubtful. Among 364 IT joins it marked 337 joins and 27 doubtful. Across the broader frame it did mark spaces at 30 IT joins. The zero column belongs to this selected comparison.

| Selection | Strings | Sites | Pairs | Doubtful sites | Lower | Half | Upper | Strings with definite confirmation |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| IT primary |151|627|530|74|.60794|.77113|.93433|108|
| Six other IT gaps match |109|464|395|56|.57425|.74393|.91361|75|
| Same effective IT I/H/L labels, including unknowns |81|301|222|39|.57683|.75858|.94033|53|
| Both restrictions together |56|211|153|27|.55595|.73929|.92262|36|
| Different gatherings |113|426|335|49|.60256|.76525|.92794|78|
| ZL strict only |41|118|83|0|.92195|.92195|.92195|38|
| Reverse selection on definite ZL opposites, grade IT |131|446|337|0|.81107|.81107|.81107|108|

Each restriction starts fresh. The reverse comparison reuses evidence and selects for available ZL decisions. Of the original pairs, 232 had no further common letter on either side. Extensions reached six extra letters left and eight right. A line edge censored the left check in 38 and the right in 50, with 445 observed differences on both sides. [All joint lengths and reasons](rc/tables.md#context-beyond-the-original-eight-letters).

**Uncertainty.** Each site has one coefficient, its signed pair multiplicity divided by its string's pair count and by 151. All uses have the same sign. Starting from all joins (.732098), spend up to r spaces on the most negative coefficients for the minimum or the most positive for the maximum. A separate discrete optimization verified attainability for every budget. The minimum bottoms out at r=27 (711896/1171005), the maximum at r=47 (1693/1812). Both stay above .20 throughout. All spaces gives .810165. The half convention gives the midpoint, without estimating the chance of a space. [All slope changes](rc/tables.md#effect-of-allowing-up-to-r-doubtful-sites-to-be-spaces).

**Dependence.** Remove a unit and recompute all pairs and weights. First calculate the effect of losing entire strings at their original averages, then the additional movement within survivors. The ranges in each column need not occur together.

| Removed one at a time | Lower endpoint range | Strings lost | Change from lost strings | Change within survivors |
|---|---:|---:|---:|---:|
| 43 sheets |.5730 to .6331|0–33|−.0249 to .0286|−.0126 to .0126|
| 16 gatherings |.5764 to .6375|0–93|−.0198 to .0330|−.0227 to .0047|
| 30 middle pairs |.5738 to .6252|1–25|−.0341 to .0172|0|

Without gathering 20 there were 58 strings, 153 pairs, 37 confirmed strings and bounds [.57845, .88218]. In 2,000 resamples of the 43 sheets, a pair receives the product of its two original sheets' multiplicities. Copies never pair with themselves. Renormalize inside surviving strings and average them equally. Between 13 and 139 strings remained, median 78, no empty draw. The 2.5th, 50th and 97.5th percentiles were (.493, .596, .690) lower, (.698, .763, .819) half and (.876, .932, .970) upper. These describe sensitivity to the observed sheets.

**Reassignment.** Shuffle all three values within each literal string, including the 37 sites lacking a partner on the selected strings. Six selected strings and 30,803 overall were immobile. Changes numbered 190–269 (median 230) across the selected strings, 362–479 (422) overall. Reassigned lower endpoints ranged from −.300 to .045. The original strictly beat 999/999 with zero exact ties, above 950. Independent reconstruction shuffled site indices and verified every saved numerator and movement count. Layout or shared editing can violate conditional exchangeability. No significance claim. [Scores, uncertainty budgets, omissions and reassignments](rc/score.json)

## Checks with known answers

Use the same layout with invented second choices, one per site. Transfer copies IT with probability .70, otherwise a fair coin. Rivals use independent .20/.80 high-low probabilities set per string, per sheet or the mean of both rates. Independently hide 10% as doubtful. Each trial uses the same screen including the .20 minimum, positive six-gap and deletion checks, 20 confirmed strings and at least 95 strict wins in 99 disruptions.

| Law | Calls / 100 | Wilson 95% range | Mean before masking | Mean lower | Mean half | Mean upper |
|---|---:|---:|---:|---:|---:|---:|
| Transfer |100|96.3–100%|.699|.522|.627|.732|
| String |0|0–3.7%|−.002|−.101|−.001|.098|
| Sheet |0|0–3.7%|.003|−.093|.004|.100|
| Mixed |0|0–3.7%|−.007|−.104|−.006|.093|

All planted cases passed every condition. All rivals missed at least the effect threshold, with overlapping failures tabulated in [calibration](rc/calibration.json). This clears 80/100 and ≤5/100 for the specified strong link and rivals. Shared source decisions can pass too.

## How often must a fixed eight-letter rule fail?

A rule must give one answer for each string. With P spaces and N joins it misses at least min(P,N), achieved by choosing the majority. Add across strings because each site has exactly one center. This is a best possible fit on these records. It needs no independence and gives no estimate for new text.

| Eligible judgments | All errors / sites | On strings crossing sheets in original frame | Crossing sheets within eligible subset |
|---|---:|---:|---:|
| IT |184 / 48,683|173 / 22,289|173 / 22,289|
| IT where ZL definite |132 / 48,016|126 / 22,090|126 / 22,013|
| ZL definite |145 / 48,016|139 / 22,090|139 / 22,013|
| Both definite and agree |122 / 47,890|116 / 22,055|115 / 21,960|

The joint floor is 0.255% including singletons and 0.524% on strings spanning sheets among agreements. Excluding 667 doubtful ZL sites removes 52 IT errors. On the same available sites ZL has 13 more unavoidable errors than IT. Removing another 126 disagreements leaves 115 conflicting strings, of which 108 have a cross-sheet conflict. Losing one sheet can remove at most 24 such strings or 26 of the 122 errors. Losing one gathering can remove 71 strings or 78 errors.

Among 108 confirmed strings (276 edges), 78 survive a different-gathering requirement (183 edges), 75 a six-gap match (181) and 54 both on the same pair (121). The per-string survival counts and graph certificates distinguish reuse. For one string maximum disjoint sites give min(P,N,P+N−largest combined count on one sheet) pairs. A subset of positives on multiple sheets reaches every negative, while those on one sheet miss its own negatives. These are the only matching deficits. Independent bipartite matching agrees at **115 pairs** summed across strings.

Collapsing to lines gives 260 distinct edges on 295 lines and at most **100 line-disjoint pairs**. Collapsing to sheets gives 134 edges on 41 sheets and at most **16 sheet-disjoint pairs**. In each graph a saved matching attains the bound from deleting a vertex set and adding its size to the sum of half the remaining component sizes rounded down individually. At least 100 rows must be removed to hit all line edges and an explicit cover of 100 suffices. This erases cross-sheet contradictions. It need not erase within-sheet contradictions or remove every minority site.

## Third-edition feasibility and the stopping condition

The [earlier documentation](GC_COMPULSORY_CUTS_AND_PARAGRAPH_SCALE.md) identifies Claston's v101 reading, converted to GC2a. It has a distinct origin and subsequent processing by the same editor. The later RF reference combined ZL and GC. We used only the separate GC source, with separators erased inside SQLite. The [Reeds audit](REEDS_LOCATED_READING_AUDIT.md) found no usable case-by-case photocopy grades. Neither E2395 nor E2410 supplied trial records.

One new read-only projection required original page, group, split, numeric locus, class, version and ownership. The pre-outcome IT frame supplied admission. No ZL grade, GC cut information, segmentation count or optimization entered. Of 1,355 lines, 866 included unmapped characters, 44 differed after fixed conversion and 445 matched throughout. Of 12,435 centers there, 2,575 fell inside an expanded GC character and 9,860 were possible. Only 194 of the original 627 participating sites remained available and only 65 on 59 lines still had a partner. This is evidence of correspondence after a partial mapping.

Opportunity receipt and [all gathering deletions](rc/tables.md#gc-separators-erased-in-sql) give **22 strings, 45 pairs, 20 line-disjoint pairs on 21 sheets in 11 gatherings**. The full screen required 20 strings, 20 pairs with no shared lines, ten sheets and four gatherings. The additional minimum of ten disjoint pairs after every single gathering deletion fails only at gathering 20. Eight strings and 23 pairs then permit at most nine line-disjoint pairs. This optimum was checked inside the erased projection by matching and a component upper bound. Independent checks also verified incremental conversion and reconstructed the restricted pair set from surviving sites. Only the full matching was retained with its certificate, so the saved deletion totals alone cannot reconstruct the deleted graphs. **No GC grading or follow-up proposal.**

## Why agreement cannot identify the cause

In invented records let A and B be editions, H an equally common binary true state. Two readers with independent symmetric error .20 given H give the ordered 00, 01, 10, 11 probabilities (.34, .16, .16, .34). Alternatively A has that error rate, and B copies A with probability .36, otherwise guessing fairly. Exactly the same table results. Across independent occurrences the contrast for B given opposite A is .68−.32=.36 in both. The copying parameter is illustrative.

Let C observe H independently with .20 error. The C versus A contrast still equals .36 either way. But B and C agree .68 in the first example and .5648 in the second. That distinction requires known independence and reliability. If C instead copies A with probability .36 and guesses otherwise, **the entire triple distribution** with either B becomes identical to the second example with independent C. With prevalence .65 the original two fixed models differ in margins. A parent model taking the conditional B rates from the independent table can still reproduce that table. A located physical observation with documented provenance, independent calibration of judgments and treatment of ambiguous cases would be required to make a claim about visible space.

Using only the sheet pattern of the 20 line-disjoint opportunities, imagine testing whether C favors the IT orientation more than its reverse. With p and q the C space rates conditional on IT space and join, the independent pair has win probability p(1−q) and loss probability (1−p)q. Condition on discordances and use an inclusive fair-sign upper tail ≤.05. Summing over discordance counts and independently adding one pair at a time agree. The call probabilities are 2.34% under fair choices, 61.90% for (.68,.32) and 56.77% for the independent unequal-prevalence example (43/59,16/41). This is sensitivity to agreement alone.

In 2,000 panels each, the balanced independent example gave 62.35% calls, falling to 38.40% with .20 site abstention, 36.45% with .20 whole-sheet loss and 18.60% with both. Under both losses the mean remaining sample was 8.07 pairs, only 4.57 discordant. Sharing a random tendency to follow IT within a sheet raised fair-case calls without losses from 2.40% to 12.35%. The independent sign reference can fail badly. [Stress table](rc/tables.md#invented-third-judgments). These are artificial outcomes only.

## Audit and restart

The [invented tests](../tools/check_rc.py) included 729 unknown patterns with all completions, 729 three-sheet tables and all 1,024 graphs on five vertices. The shared-site example gave [0,.75] at one space and [0,1] unrestricted. Sheet dependence lowered variance from 13/72 to 1/8 on the specified six-pair example. No universal direction follows. An empty artificial sheet resample exposed an undefined mean before lock. The locked procedure counts these explicitly. The [intake tests](../tools/check_rc_frame.py) checked ownership, substitutions and exclusions. GC tests covered 256 separator substitutions. No technical refusal in the measured stages.

Registration b957841771, operational lock 396c4ec19d, calibration checkpoint e67c1e2371. All intake, simulation, target, graph, GC and planning stages complete. For local receipt verification only, stop on a failed command.

```
python -I -B tools/check_development_groups_20261220.py
python -I -B tools/rc_verify.py score
python -I -B tools/rc_verify.py conflicts
python -I -B -S tools/rc_tables.py check
```

