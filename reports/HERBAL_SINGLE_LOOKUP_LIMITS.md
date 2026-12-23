# Can single pictures supply independent positions?

18 December 2026 · **Park the historical pilot.** The 24 exact title links could grade individual choices among 220 indexed source faces if the pictures became independently accessible and maskable. The authorized source version lacks a verified frame key. Even perfect recovery on these titles would leave only two known same-leaf tests of order. No images viewed or fetched, title decisions changed, outcomes scored or new manuscript records read.

## Frame custody

Source BnF Mandragore, September 2026, retrieved 18 December 2026. [Source inventory and SHA-256 pins](../literature/notes/HERBAL_SUCCESSION_SOURCES_20261218.md) · [Europeana item records, rights and pins](../literature/notes/HERBAL_TITLE_RIGHTS_20261218.md). Both records explicitly name a descriptive manifest. [BnF API documentation](https://api.bnf.fr/fr/api-iiif-de-recuperation-des-images-de-gallica) distinguishes manifest metadata from the digital reproductions. On 18 December one metadata-only request per listed URL returned HTTP 403. No retries, fallback services, redirects followed, response bodies retained, images or thumbnails requested. The Europeana records themselves have no side-labelled canvas roster.

| Role and designated version | Catalogue check across the whole book | Manifest check |
|---|---|---|
| Query Latin 17848, original [btv1b104651858](https://gallica.bnf.fr/iiif/ark:/12148/btv1b104651858/manifest.json) | All 198 units carry pointers on this version. Each of 195 indexed faces has one distinct frame reference, including all 177 clean faces. Multiple units on one face share it. | Independent canvas labels unverified |
| Source Latin 17844, documented whole volume [btv1b10032359h](https://gallica.bnf.fr/iiif/ark:/12148/btv1b10032359h/manifest.json) | 0/292 unit pointers on this version, hence 0/259 indexed faces and 0/220 clean faces resolved by that route. Decoration pointers are for a different digital object. | Independent canvas labels unverified |

These zeros concern **verification**, not missing scans. The missing evidence is a permitted, authoritative version-specific table of volume identifier, folio, side and unique frame/canvas identifier through the full field, with repeated, missing or composite views flagged. No transfer of frame numbers across versions, offsets or inference from display order. [Gallica terms](https://gallica.bnf.fr/accueil/fr/html/conditions-dutilisation-de-gallica) allow a route for credited noncommercial local use of ordinary BnF public-domain reproductions, subject to the conditions in the item notices. That does not establish availability, rights to a different reproduction or permission to distribute a masked test. Any delivery requires a specific check of attribution, access terms and third-party exceptions. No new material was retained.

## How large is the field?

Use only the frozen historical records and locator grid. Single means a unique complete written match across the two full inventories, with both sides clean under the [existing decision](HERBAL_INSCRIPTION_FEASIBILITY.md). No plant name, heading, location or preselected menu available to a hypothetical reader. A title key is an answer for **same recorded title**, with picture correspondence still uncertain.

| Inventory | Query 17848 | Source 17844 |
|---|---:|---:|
| Faces inside indexed folio envelope |204|282|
| No single-face catalogue record |9|23|
| Multiple units on face |2|27|
| Other excluded indexed faces |16|12|
| Clean faces (recto, verso) |177 (93,84)|220 (112,108)|
| Clean leaves / both faces clean |99 / 78|126 / 94|
| Within clean field, no usable inscription |60|27|
| Repeated complete inscription in this book |12|6|
| Unique here, no complete exact match there |80|161|
| Unique here, repeated there |0|1|
| Unique in both, other face excluded |1|1|
| Clean single links |24|24|

The last six rows partition each clean field. In the source the 27 unkeyed cases comprise 13 ellipses, six discourse fields, four multiple, three doubtful and one other opening. The query has 40 ellipses, 14 discourse, two doubtful, two missing, one multiple and one empty. No dropping difficult rivals. A full clean query screen would grade 24/177 (13.6%) on these positives. A known-match lookup has 219 alternative source faces per query, 5,256 ordered distractor offers in total and only 24 keyed opportunities. The 196 unlinked source faces remain options. Unindexed or excluded faces are unresolved outside this field. A uniformly random single choice would hit 1/220. Selecting among just the 24 answers would reveal a substantial part of the task.

**Absence.** Withholding just the exact answer permits 24 artificial omission trials over 219 choices. Withholding its whole leaf leaves 218 choices for 22 queries and 219 for two. A matched positive should lose the same number of other cards, with no size or repeated-query cue. Keep positive and omission presentations in separate blinded allocations. Each reuses its original evidence. No naturally absent picture is certified by failure of the title rule. Repeated depictions, aliases or a mismatch of title and picture could make another card defensible.

## Dependence, direction and alternatives

* The 24 keys occupy 22 leaves on each side. By query→source, nine are r→r, one r→v and fourteen v→v. The inverse lookup is a reuse of the same links. Each volume has 18 isolated keyed positions and three runs of two on the numbered grid. Only two runs coincide in forward order. Both are r/v. The third query run spans three source face steps. No reverse adjacency was observed. No new matches were inferred.
* Exactly 22 keys can coexist without leaf reuse in either book. The two common r/v links each cost one of their two endpoints and the other 20 are on separate leaves. For 18 of the 24 anchors in each volume both adjoining numbered faces are clean. The source additionally has five anchors with one neighbor and one with neither. **17** anchors have both neighbors in both books, at most **12** with no leaves shared across their windows. Requiring a further forward face for a shift foil gives **15**, at most **11** leaf-disjoint. This uses physical foliation only, never scan numbers. A clean neighbor need not be an equally plausible rival.
* With ordinary bifolia and known collation, the 22 separate leaves in either volume represent 11–22 sheets. For a leaf-disjoint set of 22 links each book's remaining conflicts form a matching. Their union consists of paths and even cycles, so one color class gives at least 11 simultaneous sheet-disjoint links, and 11 can be sharp. Without the collations no particular multi-link subset is certified this way. A sheet reused across blocks, one artist or a shared exemplar can reduce statistical independence further. The [two paired examples](HERBAL_INSCRIPTION_FEASIBILITY.md) may belong to a single copied run.

## What do good single choices imply about two choices?

A hit requires the correct complete choice. Count an abstention as a miss. For n identical paired opportunities with a correct fronts and b correct backs the number correct on both lies in **[max(0,a+b−n), min(a,b)]**. The lower endpoint separates hits as far as possible and the upper nests the smaller set. Both constructions attain the bounds. Multiplying rates requires independence. Accuracy conditional on calling must first be multiplied by coverage for each side. With no call counts it supplies no positive lower bound.

If H hits are pooled across 2n endpoints plus t unrelated singles, the sharp bounds are **[max(0,H−t−n), min(n, floor(H/2))]**. Place up to one hit per pair and fill the unrelated positions first to minimize doubles, or fill complete pairs first to maximize. Here n=2 and t=20. Even **22/24** permits zero complete pairs. Only 23 forces one, and 24 forces both. This says nothing about unseen matches in other strata. For partial overlap with the intended n pairs, if a measured front sample has h hits and only u of its m cases are in the intended set, at least max(0,h−(m−u)) and at most min(h,u)+n−u intended fronts can be right. Apply separately to backs before intersecting. Disjoint selections allow every rate from zero to one.

**Invented check.** With two adjacent true position pairs (0,1) and (4,5), predictions (0,1),(8,11) give one recovered pair. Predictions (0,11),(8,5) give zero. Both get one of two fronts and one of two backs right. Repeating (8,9) on both gets every adjacency and zero endpoints right. Even if the two readers never communicate, class-specific difficulty can concentrate failures on the same leaves.

For the previously released [21-sheet 1/A ceiling](HERBAL_BACK_FEASIBILITY.md), grant one known pair per sheet solely for arithmetic. With 34 hits on those very 42 positions, 13–17 pairs could be completely right. No such hit counts or independent answers are available there. Even 21 perfect positions measured only on fronts give a lower bound of zero pairs. In a hypothetical fair, independent binary direction contest all 21 sheets would need 15 wins for a one-sided .05 sign test (82,160/2²¹), or 16 for a two-tail direction search (55,792/2²¹). These are design illustrations. Two independent historical successes would have one-sided tail 1/4. No reason to treat either roster as exchangeable fair trials.

## Order requires a different check

The clean source grid has 94 within-leaf forward opportunities and 92 across turns. Independent uniform draws with replacement have 186/220² forward adjacency probability. Conditioning on a recto then verso gives 94/(112×108). Counting either direction doubles the unrestricted chance. These calculations illustrate the effect of menu restrictions. They cannot supply a null for drawings with uneven salience, correlated errors, local style or repeated default choices.

For **single recovery**, a masked reader would choose one among the entire clean field or reject, without any order. For **order**, freeze separate position-blind choices, including failures, before testing signed adjacency. Compare true front/back units against wrong pairings of intact back blocks in the same independently assigned hand, style, quire and availability strata. Keep source neighborhoods and all original menus fixed. Exchange only equal-length, equally eligible back runs, preserving their internal order and missingness. Exclude block seams symmetrically. Include identity, reverse-direction and shifted-neighbor diagnostics fixed in advance. This destroys the true association without globally shuffling the style sequence. It requires genuinely exchangeable replicated blocks and no same-leaf show-through, writing, border, cropping, reader or identifier cues. Two nearby examples do not establish such a null.

An excess of correct forward neighbors over these controls would indicate order information beyond broad resemblance **under those assumptions**. Even two perfectly identified subjects can be adjacent through standard ordering or a shared model. Showing *prediction from the front* requires withholding the second lookup entirely, nominating a successor and having it independently graded against plausible wrong and absent alternatives. Independent distinctive order deviations or external production evidence would be needed to separate copying from common ordering. No historical calibration of that stronger claim and no transfer follow.

[Counter](../tools/herbal_single_capacity.py) and [independent checks](../tools/check_herbal_single.py) run locally with `python -I -B -S` followed by the corresponding script path. Conflict-graph recursion, exhaustive component packing and direct subset enumeration agree. Small binary enumerations check the sharp bounds and invented examples. Neither script uses network access or reads a title to create a link.
