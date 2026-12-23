_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# A short final line does not measure the room available before its last word


## What the French photographs and editions identify

The sample fixed two photographed prose sides of BnF français 24432, Aristote on f.61r and Songes on f.295r. Each has two columns of 38 lines. Of 152 ALTO line addresses, 116 could be assigned a unique aligned, usable diplomatic/expanded TEI row under the registered matching rule. The TEI paragraph marks are editorial. The two physical sections transmit different works in the same manuscript. Uncertain or unaligned lines remain in the physical denominator. The saved line record retains hand, column, editorial paragraph and wrap status where an alignment exists. [Source versions and earlier image measurements](HISTORICAL_PREWORD_ROOM_2026-11-30.md)

| Same photographed line | f.61r | f.295r |
|---|---:|---:|
| Paired lines / photographed lines | 50/76 | 66/76 |
| Paired lines at an editorial paragraph end | 1 | 3 |
| Paired lines ending in a divided word | 16 | 18 |
| Median nonfinal width, written / expanded | 33 / 33 | 27 / 27 |
| Crossed 10% spare-room cutoff, all expansions | 2 | 1 |
| Crossed 10% cutoff, final word alone expanded | 2 | 0 |
| Crossed 40% cutoff, either intervention | 0 | 0 |

All three full-rendition changes went from intermediate to tight. Both pages met the 0.12 coefficient-of-variation filter in both renditions. A photographed line's true pre-word room cannot change when an editor expands that word in transcription. This paired observation directly demonstrates misclassification potential. Physical classification errors cannot be counted because the 24-site validation produced **zero usable physical classes**. Five sites lacked a unique paired reading, thirteen lacked a verified right edge, and all six remaining sites failed the predeclared final-onset check in the ruled column. ALTO gives whole-line boxes on these pages. Their right edges track ink. Site-by-site geometry, classes and exclusions

## Which controls the proposed detector distinguishes

The common pipeline learned final forms on f.61r and applied them unchanged on f.295r. The simulated page used a 27-cell width fixed independently of the source and measured position before shortening. In the pressure condition, a word could shorten when five cells or fewer remained at its onset. The other controls shortened eligible final words, only paragraph-final words, or words chosen by a position-blind hash mask. Oracle tag counts describe known choices; these labels never entered feature selection.

| Arm | Learned final signs | Oracle-tagged final words on held side, out of 66 | Held ratio of slack-final to tight-nonfinal excess |
|---|---:|---:|---|
| Genuine TEI abbreviation | 0 | 8 | Unassessable |
| Simulated onset pressure | 1 | 41 | Unassessable |
| Line-final convention | 1 | 63 | Unassessable |
| Paragraph-end convention | 0 | 3 | Unassessable |
| Position-blind shortening | 0 | 16 | Unassessable |

All arms retained both pages under the filter. The pressure and final-convention arms both yielded a learned final sign. The held side supplied zero slack paragraph-final lines in every arm. The ratio therefore failed to distinguish either construction, even with known choices available separately. No general error rate can be estimated from these two prose works. [Common detector](../tools/paragraph_room_historical.py)

## What can be counted in the eligible manuscript

The stored flags come from literal IVTFF start and end markers in each transcription. A marked end here is an explicit end or an immediately following ordinary line with a start marker. An unmarked line needs an adjacent, identifiable ordinary successor. The two witnesses share 1,082 addresses with readable marker status before the page/width filter: 815 unmarked agreements, 259 marked agreements, and eight disagreements. These labels reflect the transcription conventions and are not independent observations that the scribe intended a paragraph break. No sealed data were queried. The SQL projected only lengths, labels, and physical metadata.

Counts in each cell below give lines / physical sheets. The middle band is retained in the data and omitted from this four-way comparison.

| Witness and convention | Tight unmarked | Tight marked | Slack unmarked | Slack marked |
|---|---:|---:|---:|---:|
| IT, literal | 1,330 / 39 | 46 / 18 | 0 / 0 | 180 / 31 |
| ZL, literal | 500 / 31 | 12 / 8 | 0 / 0 | 100 / 19 |
| Agreed, literal | 442 / 27 | 8 / 6 | 0 / 0 | 92 / 17 |
| IT, compound | 1,300 / 37 | 38 / 18 | 0 / 0 | 187 / 30 |
| ZL, compound | 469 / 29 | 11 / 9 | 0 / 0 | 99 / 21 |
| Agreed, compound | 423 / 25 | 7 / 7 | 0 / 0 | 89 / 17 |

After filtering, agreement on both class and mark was 635/670 overlapping lines under literal units and 626/649 under compounds. In VAL, the small tight-marked cell has four literal or three compound lines across just three sheets. Even ideal binary sheet directions there give only eight possible direction patterns. The absent slack-unmarked cell leaves the pressure-by-paragraph interaction unidentifiable from this roster; power for an unconstrained four-cell comparison cannot reach the proposed 80% at controlled size. An assumption that the interaction vanishes would supply the missing contrast by fiat. The three occupied cells can describe associations with transcription length. Aggregate counts · Agreed layout roster

E1119 lacked a physical pressure panel and E1146 stopped at paragraph support. E1364–65 had already related marked breaks to shorter lines and word count. E2346 tested recognition of a hidden line break. E2350–51 showed that shortness can locate 36/39 marks given page totals. Fontenay and the Psalm witnesses supplied too few demonstrable changes in capacity for a full word. The new checks isolate a final-word representation change on the same photograph and measure the joint empty cell. Reopening would require independently measurable pre-word room on both marked and unmarked lines, verified paragraph status, and historical examples where pressure and position make different successful forecasts. [E1119](E1119_SPACE_PRESSURE_FEASIBILITY_REPORT.md) · [E1146](E1146_PHYSICAL_WRAP_FEASIBILITY_REPORT.md) · [E1364](E1364_MARKED_RUN_BREAK_LENGTH_REPORT.md) · [E1365](E1365_BREAK_LENGTH_GIVEN_COUNT_REPORT.md) · [E2346](E2346_HIDDEN_LINE_BREAKS_REPORT.md) · [E2350](E2350_MARKED_LINE_CUTOFFS_REPORT.md) · [E2351](E2351_HIDDEN_PARAGRAPH_MARKS_REPORT.md) · [Fontenay](FONTENAY_ROOM_FEASIBILITY.md) · [Psalm](PSAUTIER_MASKED_MARGIN_DECISION.md)
