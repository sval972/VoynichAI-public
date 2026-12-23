_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# What a recorded break means | E2414


## Evidence by field

|Field|Shared convention or transformation|What differs or is separately evidenced|Remaining unknown|
|---|---|---|---|
|Reading|Both releases use IVTFF 2.0 and EVA-family conventions. René Zandbergen converted IT and worked on ZL.|IT 2a (2023-02-02) derives from Takahashi's 1999 reading through the Landini–Stolfi interlinear. ZL 3b (2025-05-13) expands and revises the Zandbergen portion of LZ/EVMT.|Distinct reading histories do not establish independent locator or break decisions. IT is not today's TT.|
|Electronic lines|The parser reconstructs wrapped records before flagging and trims outside whitespace. It keeps source intervals. Empty or comment lines do not generate loci.|Both projections passed increasing interval checks. The 2,978 common ordinary side/number keys have identical locator and P0/P1 codes. ZL has one more ordinary key.|No evidence here that electronic line count measures ink baselines or that every drawn row is present.|
|Physical sequence proxy|Page-local numbering increases from one. The locator relates to the previous **number**. + generally means below and * returns to the margin below. @ alone cannot establish continuity. = can mean another locus on the same line. P1 denotes a horizontal offset.|Within each release require adjacent numbers and adjacent inserted records, with incoming + or *, constant zone, ordinary rows and no known ambiguous placement. There are 2,347 / 2,301 usable joins respectively.|The insertion check assumes the accepted snapshot preserves the builder's order. The builder populates an empty ordinary table in parser order without assigning row IDs. Monotone intervals corroborate it. A later rewrite or shared editorial omission could evade a check on stored rows.|
|Paragraph start|IVTFF introduced the dedicated start notation in version 1.6 on 21 November 2019. The current specification places it first, alternating with ends on the same page.|IT's underlying reading predates that notation. A converter could supply it. The raw field and flag agreed on marker presence. Admitted starts also had to be single and at the edge.|No per-mark attribution of who chose the boundary. An end and a start need not be two observations.|
|Paragraph end|The end notation belongs last. Both flags come from literal presence anywhere in a reconstructed record. The standard leaves judgment to the transcriber.|A local join is marked only with both facing markers, unmarked with neither. Contradiction is unusable. IT has 358 compatible marked joins and ZL 345.|Neither an absent pair nor a present pair establishes a writer's paragraph. Outer status elsewhere is not inferred.|
|Words and gaps|Same local E2412 parser rule. Reject uncertain tokens and both neighbors of uncertain separators. Keep original ordinals. First and last are never restored after a loss.|Even with the same break, only 255/728 common windows have equal original widths on all three scored lines. Only 54/728 have identical retained index lists on those lines.|Matching indices alone need not denote the same written units. Common editing or uncertainty may align selections.|

Sources are the versioned source inventory, the retained IVTFF specification issue 2.0.2, format 2.0.1 (revision record line 137, §§6.4, 6.6, 6.9–6.10 and cautions at 839–844), [parser](../../src/corpus/ivtff.py), [builder](../../tools/build_corpus.py), [E955 code lineage](../E955_PARAGRAPH_FLAG_CODE_LINEAGE_REPORT.md) and local rule. The newer specification informs interpretation, without establishing which decisions the older files used. [E2358](../E2358_CROSS_READING_BREAKS_REPORT.md) required three readings, other eligibility and adjacency of electronic lines. Its zero positives cannot be applied here.

## Disagreements available before reading outcomes

Of 2,289 common usable joins, 333 have both editions marking a break and 1,930 have neither. At the other 26, IT alone marks 17 and ZL alone nine. They cover 18 sides, 11 sheets, 14 TRAIN and 12 VAL joins. An additional 58 IT and 12 ZL usable joins lack a usable counterpart. They cannot be counted as disagreements.

[Independent structural enumeration](../../tools/paragraph_distance_provenance.py) lists the 26 by the row **before** the join. Twelve have equal original widths for both rows in both views. Twenty-five touch at least one five-record candidate in both views before the one-break test. The twenty-sixth has no such common opportunity. After that test, 12 appear within windows in both views with different centers, seven only IT, four only ZL and three neither. Of the 23 touching any retained window, ten have both widths equal (five marked in each direction). These categories are descriptive, never a replacement study cohort.

There are 1,569 common candidates before requiring exactly one break. Of these, 1,488 have the same four-bit break pattern. All 728 jointly retained windows agree on the break and direction. **A shared-center comparison removes every observed mark disagreement.** It cannot tell whether a different mark would change the effect at an otherwise identical center. The 26 same-address disagreements could motivate independent measurement of spacing, alignment, offsets and damage at identical positions, paired with agreed joins and without word outcomes. Independent physical observations and a record of how each editor placed markers are missing. No individual line break or paragraph choice here is certified independently twice.

## Exposure and accounting


Of 2,379 IT candidate starts, sequential checks removed 136 gaps, 352 placement failures, 754 without marks, 211 with multiple marks and 56 short interiors. Of 2,380 ZL starts the corresponding losses were 132, 450, 721, 196 and 106. No additional zone or orphan loss after those earlier checks. The scanned starts count five consecutive projected records on the side before testing numeric and physical continuity. Retained windows reuse 890 of 1,483 scored IT rows and 775 of 1,340 ZL rows at least twice. The most represented sheets carry 109/870 and 106/775 windows. A single join can contribute up to four centers.

|Reading and original label|Windows / sides / sheets / marks|Earlier same windows / sheets|Later same windows / sheets|
|---|---|---|---|
|IT TRAIN|494 / 49 / 25 / 181|251 / 24|243 / 23|
|IT VAL|376 / 29 / 19 / 151|190 / 17|186 / 15|
|ZL TRAIN|435 / 43 / 22 / 167|221 / 22|214 / 19|
|ZL VAL|340 / 27 / 17 / 148|175 / 15|165 / 13|

Sheets can cross split labels. Below are **occurrences** in windows, including repeats. Each width cell gives total original slots, retained interior slots and losses beyond removing the two original edges. Flags count opening and closing occurrences at the two flanks. [Full role and adjacent-interior totals](inventory.json).

|View, same flank|Center|Same|Across|Same opens / ends|Across opens / ends|
|---|---|---|---|---:|---:|
|IT earlier|3562 / 2677 / 3|4537 / 3648 / 7|4446 / 3563 / 1|179 / 0|180 / 44|
|IT later|4401 / 3542 / 1|3737 / 2879 / 0|3941 / 3079 / 4|0 / 163|43 / 158|
|ZL earlier|3327 / 2167 / 368|4211 / 2834 / 585|4110 / 2768 / 550|172 / 0|167 / 36|
|ZL later|4008 / 2699 / 551|3471 / 2275 / 438|3674 / 2476 / 440|0 / 143|43 / 126|

The same flank has greater total retained width when it is earlier and less when it is later. The two recorded roles are also uneven. Removing outer tokens and averaging directions cannot force comparable interior word classes.
