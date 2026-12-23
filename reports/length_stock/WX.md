# W–X · An adjacent discrepancy is not evidence that a space moved

22 December 2026. [Locked design](W.md) at 2f8e97fe4d · [Finite calculation](UV.md) · [Simulation and exact nulls](../../tools/move_coincidence.py) · [Parser and dependence checks](../../tools/move_editor.py).

## W · Forty invented books per law

Mean values per book of 24 rows. Excess is observed minus expected links ± book SE. Report the row null first and the position-band null second. Both keep all common positions fixed. A forced right link starts at the first edition's earlier exclusive cut.

|Mechanism|Links|Forced right / left|Ambiguous rows|Expected, row / bands|Excess, row / bands|Book calls|
|---|---:|---:|---:|---:|---|---|
|Nested|0|0 / 0|0|0 / 0|0 / 0|0 / 0|
|Noisy|4.600|2.300 / 1.925|.375|4.130 / 4.235|.471±.240 / .365±.207|1 / 1|
|Shared parent|5.225|2.450 / 2.325|.450|5.269 / 5.233|−.044±.318 / −.008±.220|1 / 1|
|Edge density|13.925|5.600 / 6.475|1.750|12.825 / 13.892|1.100±.325 / .034±.218|0 / 0|
|Planted right|25.200|25.200 / 0|0|7.438 / 12.611|17.762±.396 / 12.589±.354|40 / 40|
|Planted left|25.775|0 / 25.775|0|7.588 / 12.413|18.187±.328 / 13.362±.259|40 / 40|

No shifts were planted in the first four mechanisms. Even **forced** links there are incidental. In the last two, disjoint neighboring changes give an entirely favorable case. Every intended link is recovered, with no overlapping alternatives. Wilson 95% ranges per 40 books are 0–.088, .004–.129 and .912–1 for 0, 1 and 40 calls. Each nested book had a constant null and abstained. Other books all had variable support.

|Mechanism|Sheet calls, row / bands|Sheet abstentions, row / bands|
|---|---:|---:|
|Nested|0 / 0|320 / 320|
|Noisy|4 / 1|48 / 77|
|Shared parent|5 / 1|34 / 58|
|Edge density|5 / 1|3 / 31|
|Planted right|255 / 161|10 / 15|
|Planted left|266 / 177|9 / 11|

Denominators remain 320 sheets per condition. Each moves-*.jsonl contains 40 records in seed order with all sheet and book tails. On n free offsets the legal count is choose(n,a) choose(n−a,b) for exclusive counts a,b, multiplied across strata. A left-to-right recurrence retains the last available endpoint and takes the first legal link. Exchanging the first edge into an optimal matching cannot reduce size. A separate reverse enumeration picks the two subsets explicitly and accumulates alternating lengths. Band boundaries preserve pending links. All small rows through five offsets and all seven-offset band configurations agreed with the independent ordered subset oracle. Every held law and integer polynomial convolution was checked, the latter by packing coefficients with enough binary digits to forbid carries and summing the complementary tail.

**Counterexample.** An editor reacts to the left side of a local feature, another to its right, without either moving any mark. Each of three rows can have A then B inside the middle six and no other cuts. Conditional independent allocation gives adjacency probability 1/6 over 12, or 1/3 within six. Both call this sheet unusual (1/216 or 1/27), even if the process yields this result with certainty. No exchangeability follows from preserving exclusive counts. Sensitivity to strong displacement licenses only a possible descriptive question.

## X · What the two readings can establish

Local versions only. [Inventory history](../../literature/notes/corpus_sources.md), [source and mark audit](../paragraph_distance/provenance.md), [lineage](../trace_separation/LINEAGE.md) and [maintainer specification](https://www.voynich.nu/software/ivtt/IVTFF_format.pdf), issue 2.0.2 describing 2.0.1. Retained text SHA256 c7ad5c6f420618bd9eb1887a65a38c26f06253c49594d9515b862ed9eec00c35. No new versions, downloads or manuscript quotations. The later standard is guidance for older 2.0 files. [Parser](../../src/corpus/ivtff.py) SHA256 9400fa662fc5b4c7ac64393cade84f4bc5dbf0b02203ef61aa4e847543ec87d1. Strict reader and [quality](../../tools/repeat_admit.py) pinned in Q.

|Issue|IT 2a, EvaT|ZL 3b, Eva-|Common handling and residual risk|
|---|---|---|---|
|Provenance|Takahashi 1999 via Landini–Stolfi. The prior audit dates 2a to February 2023, inventory mentions June 2025 maintenance.|Zandbergen component of LZ/EVMT revised May 2025.|Conversion work by Zandbergen overlaps. Edition date and maintenance are separate claims. Neither determines which site came from whom. A versioned change log and per-site source trail would resolve this.|
|Divisions (§§6.6–7)|A period enters strict quality. IT contributes no spacing-only member of U's surviving rows.|A comma is uncertain. All 539 uncertainty-bearing U rows have this condition on the ZL side.|Top-level period/comma parsing preserves doubt. U’s absence of an IT category cannot establish an editorial policy across other records. A drawing marker implies separation but disqualifies the row.|
|Inserted material (§§5.6, 6.6, 7.2)|The older interlinear ancestry makes legacy placeholders a risk.|No insertion authorship can be inferred from literal EVA alone.|Whitespace is layout, legacy bare ! and % placeholders are outside current grammar. The parser strips comments, but free comments veto strict intake. Plain inserted letters survive as ordinary letters. A one-sided insertion changes whole-stream equality. No dedicated per-letter historical-insertion field established. Need aligned version history.|
|Alternatives (§6.6)|Same syntax check applied to EvaT.|Same syntax check applied to extended EVA.|Internal separators in brackets or braces are protected in splitting. Alternatives, high codes, ligatures, illegibility and nonplain characters block strict quality. Neither version is silently expanded into the other.|
|Paragraphs (§6.9)|Underlying reading predates start notation introduced in 2019.|Dedicated markers allowed, no independent mark audit.|Flags come from annotation presence with placement checked. Q needs two intact internal joins. U flags both roles, no imputed breaks.|
|Loci (§§6.4, 7.2)|Number and original interval preserved.|Same rule, one additional ordinary key in U.|Reassemble slash continuations before parsing. Require unique addresses. Locator refers to previous number. Linked fragments veto both numbered records. Missing numbers cannot license concatenation.|

[Tests](../../tools/move_editor.py) use invented f0000r identifiers only. The initial fictitious z-side was rejected by the parser, so the tests use a fictitious recto. Wrapped records reconstruct exactly. A missing number stays missing. A disputed comma beside a definite neighbor changes the attainable link count between 0 and 1. Removing a common position and compressing offsets would convert AXB to AB and force a link even under W's randomization. Preserving indices avoids this artifact. To separate insertion, displacement and omission histories one needs independent revision records or independently anchored decisions. V and W alone count compatible patterns.

Recheck from root with `python -I -B -S tools/move_editor.py` and `python -I -B -S tools/move_coincidence.py read`. No new response comparison.
