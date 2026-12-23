# Would the four-line test see editorial verse in the two Egils saga witnesses?

**Zero of the 82 and 186 quartet windows whose physical geometry was fully determined consisted of four complete, consecutive scribal lines on one page and column.** A further 188 and 79 windows lacked complete geometry under the frozen rules. Thus a negative physical-line ending comparison could miss genuine verse organized as these witnesses were. No vocabulary, forecasts, hidden headwords or cross-witness alignments were used. Structural results per stanza and folio

| Within-witness count | AM 132 fol., Möðruvallabók | Wolfenbüttelbók, Aug. 9.10 4to |
|---|---:|---:|
| Editorial verse lines |441|441|
| Coincident / elsewhere / unresolved verse ends |32 / 186 / 223|34 / 310 / 97|
| Coincidence among assessable ends |32/218 (14.7%)|34/344 (9.9%)|
| Identical locations assessable under both original and shifted physical boundaries |210|342|
| Original / shifted hits at those positions |32 / 14|34 / 18|
| Four-line verse windows, all |270|265|
| Exact / demonstrable mismatch / incomplete geometry |0 / 82 / 188|0 / 186 / 79|
| Innermost stanza groups supplying verse lines / ending folios |58 / 29|59 / 25|

The comparator moves every eligible physical end one word gap forward, wrapping within the same page. It preserves exactly 2,966 physical ends in AM 132 and 1,622 in Wolfenbüttelbók. An original verse-end gap and the inverse-shift gap must both have known geometry for paired comparison. The controlled shift is a nearby positional alternative. Overlapping windows, verses in a common stanza, and two editions of the same work limit independence.

The source parser handled structure only. The character-data handler was disabled; no lexical attribute was selected. The 6,103 and 2,106 manuscript line starts include 1,800 and 232 intraword starts respectively, counting one facsimile copy of a replicated milestone. An inside-word break never creates a gap between two words. Both neighboring physical spans remain uncertain under that rule. The final unbounded line, numbering gaps, damage, and uncertain page/column transitions also prevent some determinations. For a four-line exact match, the four verse word intervals must equal four consecutive complete physical word intervals in the same page/column. The results table dates no verse and judges no literary reading.

**Structural check.** In AM 132, an initial page milestone names 62v and a column milestone names a at gap zero; another page milestone still names 62v at gap 393 when the column changes to b. A page event alone need not identify a new leaf. Within stanza 1 on f.70v, an editorial line covers word ordinals 12,873–12,878 and the physical interval containing its last word spans 12,875–12,884. In Wolfenbüttelbók the first located example on f.32r ends at ordinal 8,641 while its physical line ends at 8,642. A separate markup-only pass found the actual event order on f.70v: stanza and line open at gap 12,872, physical line 21 begins at 12,874, the editorial line closes at 12,878 and physical line 22 begins at 12,884. On f.32r the editorial close is at gap 8,641 and physical line 24 begins at 8,642. Closing an editorial line consumes zero words. A physical line start following that closing tag at the very same gap counts as coincidence. An exact four-line synthetic example and a split word with replicated line markers check both conventions. [Structural reader](../tools/egils_verse_geometry.py) · [Freeze](../literature/notes/EXTERNAL_REFLOW_AND_VERSE_GEOMETRY_20261202.md)

The two Menota sources are Andrea de Leeuw van Weenen’s AM 132 fol., v1.0, and Fabian Schwabe’s Wolfenbüttelbók, v1.1, each CC BY-SA 4.0. Previously exposed E2363 materials were unnecessary. No new registration or manuscript inference follows. [Source records](../literature/notes/MENOTA_TRANSFER_SOURCES.md)
