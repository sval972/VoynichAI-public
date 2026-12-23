_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Could a writer have consulted the word directly above?

18 December 2026 • **The four position rules can disagree. Park a manuscript comparison.** Among the stricter released lines that also have ordinary layout evidence after the opening guard, there are **eight IT pairs on five sheets, zero ZL pairs**. Only three sheets even have the row counts for four different interior choices with a comparable earlier sham. No released field set checked here locates all word starts with validated physical addresses. On invented pages a fixed column template beats every rival and a sham without consulting the preceding line.

No spelling was inspected or scored. The only observational inputs were two previously released development geometry summaries. No old result detail, reserve list, package, image or database was opened. No authority, registration or prior decision changes.

## What the counts mean

Reproducible arithmetic uses the [H/S layout producer](../tools/gallows_layout_opportunity.py) and [known-stratum producer](../tools/actual_line_roster.py) as documentation only. Run `python -I -B -S tools/staggered_line_inventory.py` from the root. The script verifies the earlier geometry pin (Git blob c9b1c9b008648c4cdc1a7a281378421473ba3261) and numeric roster SHA-256 (b3e473d9…7026d). It checks each sheet using the published [nested collation](CONJUGATE_SHEET_SPLIT_FEASIBILITY.md), keeping gaps and combining conjugates. Sheets can span splits. Quire counts refer to contributing sheets, not independent writers.

A pair uses rows numbered i and i+1 on exactly the same side, with **both** qualifying. Do not bridge gaps. Consecutive numbering does not certify that two baselines face one another at the chosen x, belong to a single column, or were written in that order. For a run of r rows at most floor(r/2) pairs can avoid all row reuse, attained by taking alternate edges. Sum runs within sides before combining by sheet. For a stricter capacity calculation give each pair its own additional earlier row on that side, strictly before i. This is a potential sham only. Scan in order and either save a suitable row for later or consume two consecutive rows and one saved row. A count of unused earlier rows suffices because every earlier saved row is available. Memoized maxima, an independent pair recurrence, all subsets of eight rows and all 2,187 seven-row absent/narrow/wide patterns agree with exhaustive packing.

| Population | Sides | Sheets | Pairs | Disjoint pairs | Disjoint triples | Sheets with triples |
|---|---:|---:|---:|---:|---:|---:|
| H ordinary layout |77|27|308|183|119|27|
| S ordinary layout |23|7|563|331|240|7|
| Combined |100|34|871|514|359|34|
| H after layout guard |57|26|163|102|69|25|
| S after layout guard |23|7|283|176|124|7|
| Combined after guard |80|33|446|278|193|32|

**Layout population.** Development sides excluded the transfer and other barred groups and the composite. H and S only. Each side's summary requires usable pitch to emit windows. Each row has matching recorded P0/P1 role and number across IT/ZL, at least three mapped boxes including slot 1, and layout evidence literally classified ordinary. That classification uses first boxes, neighbor pitch, paint and top status. No transcription opening or drawing flag is certified by it. The guard removes the [99 accepted starts through their later bodies plus proxy sham triplets](H003_FIRST_LINE_INDEX_LIMIT.md). The raw totals are structural counts before this subtraction. Neither column has all remaining holds removed. No re-selection of the 209 tall-sign sets.

Pairs / maximum disjoint, with sheet contributions sorted within each quire after this guard. The script prints the pre-guard decomposition too.

| Quire | Before | After | After, by sheet |
|---|---:|---:|---|
|1|44/26|16/10|1/1, 6/4, 9/5|
|2|36/22|26/16|5/3, 5/3, 7/5, 9/5|
|3|63/37|46/28|6/4, 8/6, 12/7, 20/11|
|4|36/22|16/10|2/1, 2/1, 4/2, 8/6|
|5|19/11|7/5|1/1, 1/1, 5/3|
|6|21/13|10/6|4/3, 6/3|
|7|32/19|23/14|2/2, 10/6, 11/6|
|8|50/28|31/18|31/18|
|15|20/12|12/8|12/8|
|17|29/17|7/5|1/1, 6/4|
|20|521/307|252/158|10/8, 34/23, 36/26, 52/33, 59/33, 61/35|

**Separate strict population.** The [scope audit](FIXED_SCOPE_PROVENANCE.md) and line filters document the inherited exclusions. The 163 IT and 46 ZL records share 44 addresses. The [strict layout](../tools/campaign_development_layout.py) uses [ordinary line eligibility](../src/corpus/ivtff.py), including at least three words, no flagged drawing interruption or linked fragment. The further guard requires certain boundaries, no opening or line one and a known stratum. Paragraph ends can remain. Equal numerical locators across maps are weaker than verified physical slots. No other target files were used to reconstruct any mask.

| Strict population | Sides | Sheets | Pairs / disjoint | Upper ≥4 / disjoint | Upper ≥6 / disjoint | Triple maxima at 4 / 6 |
|---|---:|---:|---:|---:|---:|---:|
| IT |24|18|66/46|63/44|41/30|24/17|
| ZL |6|6|9/7|7/6|3/3|2/1|
| Common address, smaller counts |6|6|9/7|7/6|3/3|2/1|
| IT also guarded H/S ordinary |6|5|8/7|8/7|7/7|4/3|
| ZL or common also guarded H/S ordinary |0|0|0/0|0/0|0/0|0/0|

Four words allow two different interior donors, six allow four mutually different ones. A triple requires the same minimum on its sham. Two or three rival rules can agree with each other while differing from physical x, so six is necessary only for **four distinct** choices. Width here counts recorded words. Nothing establishes the actual choice, amount of stagger or availability of matched shams. The IT and ZL same-ordinal interiors have 332 and 34 potential placements by summing min(upper, lower)−2. Neither is a count of discordances.

* IT TRAIN and VAL give 28/20 and 38/26. Sections H, B, P, S, T give 39/27, 1/1, 5/3, 12/8, 9/7. ZL gives 4/3 and 5/4 across splits, with H 6/4 and P, S, T one each. Every ZL edge is shared. Do not add the readings.
* Strict IT sheet contributions by quire are Q1 3/2, Q3 1/1 and 5/4, Q4 1/1, 2/2 and 3/3, Q5 4/2, Q6 1/1, Q7 2/1 and 8/5, Q13 1/1 and 9/7, Q17 9/5, Q19 1/1 and 4/2, Q20 1/1, 1/1 and 10/6. ZL gives Q3 2/1, Q17 3/2 and Q6, 13, 19 and 20 one each. Four-choice triples could occur on nine IT sheets, one ZL sheet.
* Intersecting only the two released structural descriptions by side and number after the guard leaves 49 IT, 12 ZL, 11 shared rows, no section conflicts. All eight IT edges are VAL. Q1 contributes 2/1, Q3 1/1 and 2/2, Q20 1/1 and 2/2. H gives 5/4, S 3/3. Four sheets can supply two-choice triples, three can supply four-choice triples. **Zero** paired-witness edges here is exact for these two screens together. Other sections lack this particular layout screen. No universal physical impossibility follows.


## What previous work tested

* [E1134](E1134_CROSSLINE_ORDINAL_REPORT.md) stopped at 78 variable ZL comparisons against 100 required. [E1441](E1441_ADJACENT_LINE_ORDINAL_ALIGNMENT_REPORT.md) compared numbered interior words with same-half, same-length reassignments. Informative effects went opposite ways. [E1440](E1440_LINE_SEAM_WORD_RESEMBLANCE_REPORT.md) studied seams. [E2191](E2191_SHARED_LINE_DONOR_REPORT.md) shared donor identity, [E2199](E2199_SPATIAL_SOURCE_SCOPE_REPORT.md) compared earlier text on the same versus opposite face, and [E2338](E2338_PAGE_DONOR_BANK_REPORT.md) allowed word reordering. Its [earlier-only consequence](CAUSAL_BANK_ARITHMETIC.md) bounds a particular majority on different odd/even rosters. None measures absolute word-start displacement. [E2369](E2369_DRAWING_RESTART_DECISION.md) stopped at substitution controls before scoring its 23 interruptions.
* [E2359 practice](E2359_SELECTED_LINE_PRACTICE.md) recovered the selected simulator line 19/504 and 4/75 times on fitting examples, with false admissions above its limit. It did not observe an eye movement or physical column. The held simulator choices stay shut.
* In the [restricted E026 Java build](E026_GENERATOR_BUILD_REPORT.md), pinned upstream a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7, see conf.properties 62–65, Config 290–302, SelfCitationTextGenerator 173–227, PageSourceGroupChooser 42–128, ChooserHelper 36–55 and GlyphGroup 27–28. The page mode samples an earlier line, not necessarily the preceding one. The same-position branch uses an inclusive random cutoff (configured 28, halved with a floor of 10 at line start). It sums each already written string length **plus one**. Choose the first source word whose inclusive cumulative total reaches that amount. Exact equality picks the earlier word. Beyond the source total fall back to the current ordinal clipped to the last word. A second group can be a neighbor. Other modes, random positions, modification, multiple emissions and [acceptance filters](SELF_CITATION_STATIC_LIMITS.md) break one-to-one source attribution. A proxy from delivered prefix lengths cannot reproduce every proposal.
* Priority belongs to earlier local reuse, position and line-distance proposals. See the [campaign map](../literature/notes/CAMPAIGN_EVIDENCE_MAP_2026-11-23.md), [Timm–Schinner methods review](LR023_SELF_CITATION_EMPIRICAL_METHODS_REVIEW.md), [dynamic copying review](LR021_DYNAMIC_COPYING_METHODS_REVIEW.md) and [separate calibrated port](E043_EVIDENCE_AND_DISCRIMINATOR_REVIEW.md). Their documented proximity or visual preferences do not establish this exact four-way test. This was a local documentary check, with no claim of priority beyond it.

## Why the coordinate comparison is unavailable

The [November discovery](20261123_WORD_BOX_DISCOVERY_REPORT.md) was bounded. Later [Allen documentation and source audit](GALLOWS_MACHINE_OPPORTUNITY.md) credit Ryan Allen, Voynich glyph map, CC BY 4.0, with ZL 3b and initial Voynichese boxes upstream. This is not an independent transcription. [The reader of the mixed packages](../tools/allen_repeat_inventory.py) references page, image, locus, word ordinal, box_x0/box_x1, reading, trust and letter records. Its output is aggregated and selected on spelling. The upper-row extrema do not locate the nearest start. The H/S producer computes first x, last x, slope and a line guide internally, exporting windows, footprint proxies and pitch rather than the array of starts. Paint matching uses word one, [aperture controls](../tools/aperture_geometry.py) use selected gaps. [LR049](LR049_COORDINATE_ANNOTATION_METADATA_REPORT.md), [LR060](LR060_PUBLIC_PALEOGRAPHY_METADATA_READINESS_REPORT.md) and [E135](E135_IMAGE_ANNOTATION_REPORT.md) concern restricted regions, graphs or primed candidates. None checked supplies a released, scope-cleared, independently verified row-to-slot map for these lines.

**Smallest future census, conditional on a new scope decision.** No extraction is authorized here.

1. Custodian first establishes a signed-off list for *both* rows, every rival and any sham, with exact side, panel, recording, textual line key, section, split and physical cluster. Keep early/disputed blocks, protected passage and edge windows and all older masks excluded. Require consecutive numbered rows within one uninterrupted body, no paragraph starts or ends, labels, drawing interruptions, columns, linked or truncated rows, uncertain gaps or unresolved scope. Keep siblings on the same physical sheet clustered. Do not broaden because overlap was small.
2. Require a separately approved, version-bound geometry-only derivative, or an explicitly authorized isolated projection by a custodian able to withhold every other field. A compressed mixed table would traverse off-scope bytes. Blinding downstream does not grant permission for that traversal. Authenticate the map version, image coordinate frame, offsets, scaling, orientation and line identities. Independently validate that adjacent baselines actually overlap at the target, no intervening text, no missing starts or inserted/split/merged slots, and the physical leading edges correspond to the ordinal list. Number agreement, equal word counts and box order alone fail this test. Require error evidence independent of matching words, covering indents, slopes, touching, narrow gaps, omitted boxes and rejected rows. No such validation established here.
3. Only inside isolation use anonymous side/row links, role and exclusion flags, complete ordered starts in a common deskewed frame, leading margin, ordinal, count, local line support and calibrated error bounds. No reading, word ID, confidence keyed to agreement, lower target width, trailing x or content. Validate order, completeness, unique keys and common units. Candidate starts can themselves depend on letter shapes and segmentation. The offset rival needs separately permitted per-reading prefix sums of character lengths plus separators, upstream of each target and through each upper candidate. Box widths or sign counts are different units. Do not infer those sums from the released line totals. If barred, leave that rivalry untested. Compute decisions inside, suppress reconstructible rows and publish only aggregate losses, disagreement patterns, clusters and disjoint capacities after independent recomputation. No prediction outcome.
4. The smallest discordance requires two verified rows, an interior target and two different, stable interior upper choices. A stronger template check also needs a separate earlier nonadjacent row on the same side at the same x, comparable pitch, role, margin shift, available start density and neighborhood. Do not use the target end or identity to choose any donor. Match local prior-word size and role and the candidate sizes if separately permitted, keep an explicit previous-word rival, compare margin displacements of both signs and block by template and sheet. Require a credible source of position shifts independent of content or a controlled known-source intervention before interpreting an effect as consultation. The current overlap supplies neither that variation nor a verified contrast.

## Inventions and limits

Run `python -I -B -S tools/staggered_inventions.py` ([checks](../tools/staggered_inventions.py)). Take the third lower word, followed by at least one more. Upper starts are 0,20,…,120 with lengths four. Lower starts are 20,50,80 with preceding lengths two and four. Absolute x picks **5**, ordinal **3**, x relative to first starts **4**, and cumulative offset 8 picks **2** (one-based). Moving just the lower margin from 20 to 0 or 40 changes only the absolute choice to 4 or 6. Changing only gaps, ink widths or character counts can also create or erase agreement. First start is a proxy for the margin. A common translation cancels. With equal margins and identical pitches the first three rules coincide. Even regular equal character lengths can put the simulator at the preceding slot by inclusive equality.

Select the nearest from **all** starts before rejecting edge winners. Reject ties, uncertain order or incomplete coverage. With independent bounded coordinate errors of at most e per start, each distance changes by at most 2e. A runner-up gap strictly greater than 4e suffices. Subtracting each first start doubles this conservative requirement to 8e. Add any frame or slope residual to the bound first. Equality at 4e can tie. The check perturbs all six coordinates by −1, 0, +1 for 77 certified integer cases. It also shows a missing start can change a large-gap winner. These are algebraic tolerances, no observed error estimate.

In six invented blocks a template assigns each slot a category by block and absolute column. Rows can be produced independently from that plan. An earlier nonadjacent block repeats the geometry with different categories. At two lower margins per block, absolute gets 12/12, relative 6/12, ordinal, offset and shifted sham all 0/12. Restrict to the six fully distinct cases and only absolute hits. All upper alternatives have the same length and interior role. Exact copying from above delivers the very same observations. A persistent template across blocks can instead make the sham hit too. Duplicates can make an ordinal or previous-word copy agree with the physical rival. With correct distinct slots and unequal candidate spellings, pure exact ordinal copying cannot preferentially hit the other word, but dropping two initial boxes can turn a true fifth slot into an apparent third. Repeating the same format is not replication. None of these examples measures the manuscript or decides how it was written.
