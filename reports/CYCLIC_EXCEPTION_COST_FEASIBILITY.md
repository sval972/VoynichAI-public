_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# What does an exception cost when it does not reset a cycle?

On the 49 documented Z408 emissions for the letter E, the published seven-sign order has **11 wrong transitions but needs nine deletions** to leave a single continuous legal subsequence of 40. With fresh phase on each original 17-column row it needs five deletions and retains 44. An analyst allowed to choose different classes needs only **one** deletion to retain at least 25 in one stretch, or **zero** with row resets. This contrast uses a solved historical cipher; the refit has no access to the historical values. It shows why a small exception cost cannot identify the historical key.

### Exact scope

Charge one for each exceptional occurrence of an assigned sign. It contributes nothing to the retained count and advances no phase. Other signs are free. Each disjoint non-singleton class uses the same order everywhere, with independent starting phase in each existing stretch. Let N include every original sign. Require at least ceil(N/2) genuinely retained class emissions. Removing observations to create new resets, or changing the denominator after removal, would answer another question.

Filtering a valid cyclic sequence to any subset of at least two members preserves their induced cyclic order. Partition an all-visible even class into pairs and an odd class into a triple and pairs. Use the original deletions and keep all its retained emissions. Optimizing the pieces can only improve this construction. For a class with a never-observed member, a legal retained stretch cannot reach a visible member twice: a complete turn would have emitted the absent member. Pair each visible sign with its own private unseen partner. This retains at least the previous mass at no extra cost. Conversely, each disjoint family of the smaller options is itself a realization in the larger model. The minimum over pairs, triples and private partners is therefore exact for the permissive model.

For a specified class and orientation, scan each projected stretch. At sign s the best subsequence ending in s either keeps its previous length or extends the best ending at its predecessor by one. Starting at s is free. Store predecessors to exhibit retained positions and charged deletions. Pairs retain one from every run; a private partner permits one occurrence per nonempty stretch. Of the two triple orientations keep the one with more retained emissions summed across all stretches. MASS minus retained gives cost. Because the memberships are disjoint, each whole solution adds its costs and retained masses.

### Checks and external results

An independent enumerator tried full partitions, orders and actual deleted offsets. It also compared deleting first and assigning classes second on 384 cases. The production calculation agreed with full enumeration on another 324 two-stretch cases. On all 729 ternary strings of length six, it matched both the run count for a pair and exhaustive subsequences for both triple orientations. Every published upper bound below has an actual checked set of classes, deletions and phases. For large alphabets an integer lower certificate gives each sign a nonnegative price and the retained mass an integer multiplier u. For each option of cost d and retention r, verify 60d ≥ ur minus its members' prices. Summing over disjoint options gives a lower bound by rounding up (u × target minus all prices)/60. A separate earliest-match scan for every start and orientation verified each positive price certificate. A zero lower bound follows directly from nonnegative cost. Small alphabets use the exhaustive residual-mask and unmet-target recurrence. [Production solver](../tools/cyclic_exception_cost.py) · [Independent checker](../tools/audit_cyclic_exception_cost.py)

| External input | N | Minimum deletions to retain at least half after refitting | Retained by exhibited refit | Known order, where supplied |
|---|---:|---:|---:|---|
| Z408 E only, one stretch | 49 | 1 | 27 | 9 removed, 40 retained |
| Z408 E only, original rows | 49 | 0 | 28 | 5 removed, 44 retained |
| All Z408 signs, original rows | 390 | 0 | 196 | The documented E order covers at most 49 of 390 before losses |
| Caesar, ordinary spelling | 390 | 36–52 | 217 | — |
| Caesar, planted continuous three-sign rotation on e | 390 | 20–31 | 202 | 0 removed, 51 retained |
| Same words, reordered two-word chunks | 390 | 22–30 | 203 | 4 removed, 47 retained |
| Same words, reordered three-word chunks | 390 | 22–29 | 204 | 3 removed, 48 retained |
| Caesar, reused two-word motifs | 390 | 23–34 | 195 | — |
| Planted three-sign cycle throughout | 390 | 0 | 260 | 0 removed, 390 retained |
| Repeated copies of the same six-sign phrase | 390 | 0 | 260 | Same stream as the preceding row |

The 390-sign rows use 22 stretches of length 17 and one of length 16. The historical source has 18 unresolved tail positions outside this count. The known E comparison is conditional on that one documented family. The full printed-row refit attains 196 using only observed partners; the E-only printed-row construction uses four private absent partners. The Caesar controls use one licensed historical passage with the prior chunk-permutation and motif-copying code, seed 1703, and no native lengths or masks. Rendered strings are truncated at the same external 390-position budget. Reusing motifs may change the words. One source and one constructed instance per regime provide no population error rate. [External inputs and checks](../tools/cyclic_exception_controls.py) · Z408 source receipts · Caesar source and licence · Certified outputs

The fixture `aab` needs one deletion even after refitting to retain two of three. In `abccabc`, the fixed three-member order needs one deletion to retain six; an analyst asking only for half can use a different class and pay zero. Inserting a free `z` in `abzab` also costs zero for the `ab` class. Which sign was historically inserted cannot be inferred from the minimum.


The bounds distinguish the ordinary Caesar sample from the planted continuous case at this length (ordinary lower 36, planted upper 31). The continuous and reordered-chunk intervals overlap; their exact minima could still differ. Exact copying can give the identical stream and the identical zero cost. These controls support reporting the price of a defined exception model, without using the cost to classify a writer.

A prospective native comparison could report certified intervals for each frozen E2398 panel and both absent-partner conventions. For any budget b specified independently of native transitions, a lower bound above b excludes that budget; an actual witness costing at most b exhibits feasibility. Between bounds the budget remains unresolved. Preserve the original denominators and barriers, including identical joint IT/ZL readings. Freeze any threshold and resource limits before release. On an invented 29-type, 25,160-position, 740-stretch input, 128 fixed-order scans took 0.43 seconds. Linear extrapolation gives about 26 seconds for its 7,743 options, excluding the packing search and independent replay. A modest initial plan would allow 5 minutes for construction and dual pricing plus 5 minutes for separate earliest-match verification per panel/scope, 1 GiB per process and 100 MiB of certificate storage. Exact residual-mask search can grow exponentially; a cap yields only checked bounds. The verifier must check each dual price inequality or the exact small search, every deleted address and the independent phases of a realizing construction; impossible or unverified upper bounds stay open. No native successor was registered or run. E2398's strict verdict stands. Synthetic timing
