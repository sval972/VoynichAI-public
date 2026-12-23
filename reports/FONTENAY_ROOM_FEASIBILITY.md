_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Did a Fontenay scribe abbreviate a recurring word when its full form would barely fit?

**Park at feasibility.** The edition and photographs let us locate individual words. The strongest comparisons at similar line positions either leave ample room for both spellings, have an uncertain margin, or reuse a charter copied line for line. The inventory yielded one pair of final words, ten lines apart. We have no independently repeated historical contrast that separates pressure to fit from ordinary variation in spelling and position.

## What the source permits

Dominique Stutzmann’s Fontenay release v1.0 (25 July 2022, CC BY 4.0) has 104 charter records. We read the original word-level TEI, then the separate word links and zones for nine named charters. Seven individual TIFF members supplied the necessary image regions. Original photographs are credited to Frédéric Petot and the Archives départementales de la Côte-d’Or. The receipt lists the precise archive path, size and SHA-256 for each of 31 members. The aggregate archive checksums are the publisher’s. [Edition and licence](https://zenodo.org/records/6507963) · [Authors’ description of alignment and validation](https://www.balisage.net/Proceedings/vol16/html/Lavrentiev01/BalisageVol16-Lavrentiev01.html) · Source receipts

The word-link group connects a TEI token to a bounded image zone. For example, the link for `w_Fontenay_15912` resolves to `zone-w_Fontenay_15912` on 15 H 107, image 0016. On this charter the word links include 100 validated whole words, 15 punctuation items and six word parts. On 15 H 110, image 0010, they include 176 validated whole words, 35 punctuation items and six word parts, two marked invalid. We used only validated whole-word links for the capacity measurements. The editor could see the transcription during alignment, and validation can propagate. Its status establishes an address, with uncertain precision for the first stroke at ordinary letter height. Link and validation counts

**Independent onset check.** A fresh machine observer saw eight shuffled image strips with local pixel rulers, drawn from lines 3, 5, 7 and 9 on each of those two charters. The reader had neither the filenames, expected word, box boundary nor edition. The visible onset was identifiable in six strips, three per charter. Both abstentions had competing spaces. Across the six readings, the endpoints of the observer’s intervals ranged from 2 pixels left to 31 pixels right of the supplied zone edge. The largest discrepancy was 0.264 of local line spacing. A stroke projected left above the letter body. We use 0.27 line spacings only as a sensitivity check. Eight selected strips cannot establish a general error limit. First response · Image actually shown · Comparison and image digest

## Where a comparison could be made

The 104 bodies supplied 19,115 eligible whole-word occurrences. We retained the 387 divided word elements as a separate count. We compared the exact diplomatic expansion, retaining case, within a single charter and a single stretch between recorded hand changes. A similar script description across documents does not identify a common writer. Uncertain, supplied, split or multiword expansions were ineligible. In 83 charters, 224 word-and-hand combinations had both a written abbreviation and a full form. [Extraction and eligibility rules](../tools/fontenay_opportunities.py) · Per-charter inventory

| Prospective comparison | Available support |
|---|---|
| Both instances final, at any line distance | 1 pair in 1 charter. Zero pairs within two lines. |
| Both internal, one or two lines apart, another full instance on a different line for width | 180 pairs in 32 charters. Of these, 17 pairs in 12 charters match the ordinal from the left, and 13 pairs in 11 charters match the ordinal from the right. |
| Both immediately before the last word, under the same local and width rules | 5 pairs in 4 charter records. Two pairs share an occurrence. Two records transmit a line-for-line copy. |
| One final, one initial on a different line | 10 pairs in 5 charters. Moving a whole word to the next line remains a possible response to limited room. The locations alone cannot establish that a particular word was moved. |

For a pair we compared starting coordinates, kept in line order, with the largest width of a full occurrence elsewhere in the same charter and hand stretch. This width is an observed reference, sometimes from just one other occurrence. A margin requires a physical boundary. No completed line’s ink end entered the room estimate.

| Côte-d’Or charter image | What the geometry resolves |
|---|---|
| 15 H 120, 0004, lines 4 and 14 | The only final pair starts at x=3455 and 3480, just 25 px apart. Two other full instances give a width reference of 76 px. The edition describes unframed ruling. The strips show the parchment edge but do not establish an intended right boundary across ten lines. |
| 15 H 183, 0002, lines 5/6 and 5/7 | Both penultimate comparisons reuse line 5. Each start difference is 5 px, with width references of 119 and 133 px. The recorded ruling is horizontal only. |
| 15 H 130, 0002 and 0004, first two lines | The start differences are 50 and 118 px respectively. The edition identifies line-for-line copying and an omission that required stretching the copy. On 0004 the ruling at about x=2880–2895 leaves at least 326 px at the later start against an 86 px full reference. Even allowing 0.27 local line spacings per onset and 15 px edge drift, the 118 px difference survives. Both starts still have ample room. Margin strips |
| 15 H 156, 0010, lines 15 and 17 | Penultimate starts at x=3550 and 3675. A broad physical edge interval of 4015–4045 gives at least 465 and 340 px, against 246 px from the two other full forms. At 178 px line spacing, two onset allowances of 0.27 spacings plus 30 px drift can absorb the 125 px difference. Margin strips |
| 15 H 65, 0002 and 15 H 82, 0002 | Both have internal pairs. For 65, the most demanding start plus reference width reaches x=5429, well inside the nominal frame estimated from the physical margin. For 82 it reaches x=4103. Several faint lines complicate identification of the boundary there. None of these pairs is penultimate on both lines. 82 margin strips |

These observations bound the proposed test on the screened cases. An association between abbreviation and position over a broad range of ample space would still leave open whether the scribe shortened a word to make it fit. Stable position within repeated formulas and dependence between copies would also matter. No directional abbreviation score was calculated. [Coordinate calculations](../tools/fontenay_capacity.py) · Per-pair geometry, reference widths and statuses

