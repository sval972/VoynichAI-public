# U–V · What could count as a displaced division?

22 December 2026 · [Prior evidence and scope](U.md) · Aggregate receipt · Independent intake · [Invented chain checks](../../tools/move_chain.py)

## Eligible records

Fresh guard checked 47 TRAIN and 27 released VAL groups. Same protected exclusions and reader pins as [Q](PLAN.md). U locked f0a74efe1f. Of 2,979 ordinary address keys one lacked IT, 1,046 failed paired quality, 121 lacked the required metadata and 523 had unequal whole strings. Surviving count fields are rows, internal letter offsets, sheets and gatherings. The only spacing-only combination observed among survivors was strict IT with spacing-only ZL. Neither the number nor the placement of spaces was exported or compared.

|Eligibility|Rows|Offsets|Sheets|Gatherings|TRAIN / VAL rows|Largest sheet / gathering by offsets|
|---|---:|---:|---:|---:|---:|---:|
|Strict in both|749|29,520|41|13|440 / 309|3,639 / 13,540|
|Spacing uncertainty|539|24,029|42|13|325 / 214|2,918 / 12,689|
|Together|1,288|53,549|43|13|765 / 523|6,474 / 26,229|

Bands 1–19, 20–39, 40–59 and ≥60 letters account for 86/413/609/180 rows. The last band involves just two gatherings. Both editions marked starts on 214, ends on 288, neither on 765. The remaining 21 differ in role. Agreement on letters at an address does not establish physical identity or independent segmentation. A link consumes two exclusive internal offsets on one row. Thus between **zero and at most 26,451** such links could be present by summing row floors, with no positive lower bound on even a single disagreement. One gathering could supply almost half the offsets. No actual moves measured. Do not repeat collection.

## A finite calculation on inventions

At each internal letter index write X for an exact common cut, A or B for a single-edition one and a dot for neither. Cancel X first. X and dots both sever chains. Two neighbors of unlike exclusive type may link. The graph is a disjoint union of maximal alternating runs. No matching can cross, since crossing would require a shared or common position. For a run of length 2h the only maximum pairs the first two, then the next two and so on. For 2h+1 leave any odd-ranked vertex unmatched, giving h+1 different maxima and no forced edge. Multiply these counts across runs, add sizes and take the union of forced edges. Subtract one from each exclusive count per link. A preceding B gives a left move in A-to-B order. An odd run permits 0 through h right moves, an even run forces all h the same way.

For each uncertain bit propagate both choices. Keep the last exclusive label and length of its open run. At a reset finalize the run's contribution and merge histories with identical state by extrema, multiply positive way counts along a history, intersect forced-edge sets across histories, and sum the numbers of assignments. The same future is available after merging. Thus for each field the extrema are sharp **separately**, with no combining incompatible best cases. The count of ways is for a resolved line. The count of assignments is separate. Left and right extrema and their net are carried directly. At most 2n+1 states per layer, O(n²) transitions, with up to linear set storage per state and linear bit length for counts. A missing row is unassessable.

Examples:

* ABA at the first three internal positions of four identical letters allows either direction. ABAB forces two right links, AXB none. With cuts A at 1,2 and B at 2,3, cancelling the exact 2 leaves distance two. Permitting its reuse as two one-step changes would instead suggest two movements. The evidence cannot decide that history.
* AB can be one right shift or a deletion followed by an unrelated insertion. AA alone has no links. Identical sets have one empty residual matching. On A..B an alignment grid can skip left then right or the reverse, two paths for one empty link set.
* On A?B resolving the middle as common or absent blocks either neighbor link. Resolving it as a single-edition cut changes the optimum. No selecting the resolution by the resulting direction.

Independent ordered subset matching checks all 21,845 binary row pairs through seven offsets and 7,381 ternary pairs through four, including all completions, zero and missing cases. Timed examples on 39, 64 and 96 invented offsets with periodic doubts took about .5, .6 and 1.8 milliseconds. Fully uncertain 96 offsets imply 2^192 assignments. In .31 s the bounds gave 0–48 links and no universally forced edge. These timings concern the finite algorithm only. Run `python -I -B -S tools/move_chain.py` to check the oracle comparisons without creating files.
