_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# What eight outputs can erase from an arbitrarily initialized wheel

An arbitrary starting singleton that the wheel cannot spin can disappear for good. Eight consecutive nonsingletons suffice. A width-only census found three subsequent singleton observations in IT and two in ZL after such a clearance on the same side. Allowing partial clearances gives a larger, potentially decisive comparison. The actual singleton identities remain concealed.

## Proof for the implemented wheel

The automatic line action copies from the last eight outputs once at least four exist. An edit removes one character only from a donor longer than two, then inserts zero or more characters. Its result has length at least two. Thus every singleton is fresh or an exact copy of an available singleton. The three ordinary fresh singletons are k, o and y. The Spin and line handlers can also log the literal empty-display marker as a one-character output. A fixed relabeling permits at most four fresh types overall, or three when that marker is excluded. New Line retains the donors. Clear empties them. Reloading an arbitrary prior state or pasting new external words would change the claim. [Exact UI and previous proof](RYBAK_INHERITED_LETTERS_AND_SINGLETONS.md)

Let F be the fresh set and S the set of other singleton types among the eight donors. At every subsequent step the next external singleton must come from S. Moving the donor window one step can only shrink S. With at most h possible singletons in a known window, at most h distinct external types can appear anywhere later, even if the intervening emissions were unobserved. The local necessary bound is therefore |later singleton types| ≤ |F| + h. It is sharp for a single window because repeatedly copying the oldest donor preserves every one of h distinct initial singletons. The fixtures enumerate short histories, all 256 shapes of an actual eight-position queue and every possible one-step donor class. The proof uses the closed output model and continuous writing order within each side. Restarting with new external stock mid-side would defeat it. [Fixtures and width-only census](../tools/wheel_page_survival.py)

## How much can the released observations test?

Each side receives its own arbitrary initialization. Windows can cross only verified consecutive complete lines. A hidden slot always allows a singleton. On non-strict rows an unknown span can cost all eight positions. The program remembers the smallest previously proved h across later gaps. The within-line check discards that memory at line starts. The strict archive supplies widths at admitted positions and the wider development projection retains all standing masks, including the two line edges.

| Cohort | Witness | Observed singletons | Window ends at h=0 | Later singletons at h=0 | Within-line later at h=0 | Sum of page demand ceilings |
|---|---|---:|---:|---:|---:|---:|
| E180 strict | IT | 31 | 114 | 0 | 0 | 5 |
| E180 strict | ZL | 16 | 32 | 0 | 0 | 1 |
| Wider development | IT | 48 | 130 | 3 | 1 | 8 |
| Wider development | ZL | 53 | 66 | 2 | 1 | 6 |

The development counts at h=0 through 8 are respectively **3,10,3,5,7,6,5,6,3** for IT and **2,8,8,10,2,8,4,8,3** for ZL. Overlapping window ends are counted as such. They are not independent cases. For the already published f22v.8 example the best prior width-only window still allows seven carriers of the protected four-letter subsequence in IT and eight in the wider ZL projection. Normal edits preserve or shorten that subsequence along one lineage. Arbitrary initialization therefore remains unresolved for this particular word. All counts


Keep every suffix with more singleton observations than its h bound, using the union of those addresses. This gives **10 IT observations on five sides/five sheets and 9 ZL observations on four sides/three sheets**. The face sets overlap at f67r1 and f76v. Three page-line-rank addresses coincide, although equal word rank alone does not establish ink identity. Across both rosters two sheets recur. The committed roster gives the zero-based ranks. Its selection uses no identity or distinction between two singleton types. Addresses and invented-label checks

For each candidate F, and each side, take the greatest positive excess of distinct suffix types outside F over that suffix's h. Sum these bounds over sides, then minimize over the same F for that witness. One exceptional introduction can propagate many times on a side. Taking a maximum within the side prevents charging it at every later window. Sum across sides only under the stated independent initialization and within-side propagation convention. This gives a conservative lower bound on exceptional introductions, allowing them at favorable hidden positions. It is not an exact reconstruction of every missing output.

Freeze the permissive four-type decision as a positive lower bound in **both** witnesses, report each finite result and the three-type sensitivity, and give the within-line-only comparison. All-equal invented labels give zero. A fixed invented nine-label assignment on these addresses gives lower bounds of 3 and 2 at capacity four and 4 and 3 at capacity three. Thus the geometry can distinguish the alternatives. The two witness counts must never be added. A zero result leaves this necessary condition satisfied. The older fresh-start alphabet and f22v exclusions stand. Return the roster for a registration decision before any identity extraction. [Frozen rule](WHEEL_PAGE_AND_RUNICUS_FREEZE.md) · [Optimizer](../tools/wheel_page_candidate.py)
