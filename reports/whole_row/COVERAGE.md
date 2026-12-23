_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# How many whole-row contrasts could exist?

21 December 2026 · [Decision](../WHOLE_ROW_FEASIBILITY.md) · [Pre-count freeze](PLAN.md) · First-stage ledger · Aggregate response counts

## Intake and provenance


Of 2,979 ordinary ZL records, 1,706 had no doubtful space. The structural filter lost 142 to interruptions, 14 to placement and 12 to annotations. Of the rest, 378 had multiple doubtful cuts. The single-cut frame lost 72 records on composite or panel references and 10 without a unique exact label. This left 645 records on 102 faces. Each cell fixes face, P0 or P1 class and the same number c of certain spaces, equal to segment count minus two. Before knowing any response, n rows can yield at most floor(n²/4) comparisons and floor(n/2) line-disjoint pairs by splitting as evenly as possible.

All-locus metadata then checked both sources on these faces only, by indexed address range in the locked and identified database. The SQL extracted structural identity, validity, locator, order and interruption indicators only, without words, lengths, segmentation, eligibility labels or IT counts. Source order matched the pinned ordinary metadata. The check included 2,545 IT and 2,548 ZL records of all kinds, including 250 and 258 structurally broken or linked records. Reject a face if either full order fails. Across faces, 55 had structural breaks, 25 another kind, three differing orders or kinds, and two missing or nonsequential numbers. Reasons overlap. Thirty-nine passed the simple check. Numbering alone cannot verify a count of physical rows, even on these faces.

The first aggregate was committed at 60ae8ec023 before the response program. The [second stage](../../tools/whole_opposition.py) checked the exact digest, exposure and addresses, then used unchanged E2412 ordinary intake. For each preselected row, match unspaced literals and nested cuts. An independent calculation compared direct segment lists before and after merging the single doubtful division. Both paths agreed. With a preserved and b omitted examples, all comparisons number ab and the maximum number sharing no line is min(a,b). Explicit edge enumeration and greedy matching verify both because every retained line connects to every omitted line in its cell. Cells never share a row. Sheets and gatherings still cluster them.

## Capacity

The table gives ZL-only ceilings first and actual opportunities second. Each entry lists rows / all comparisons / disjoint pairs / contributing sheets / contributing gatherings. Empty strata are zero. A single opportunity is not an independent trial. T and S are separate section codes.

| Frame | Before IT choices | After nesting and requiring opposite responses for pairs |
|---|---:|---:|
| Broad | 645 / 386 / 207 / 28 / 12 | 304 / 57 / 37 / 20 / 9 |
| Broad T text | 17 / 15 / 6 / 2 / 2 | 5 / 2 / 1 / 1 / 1 |
| Broad S marginal stars | 328 / 248 / 122 / 7 / 2 | 144 / 35 / 21 / 7 / 2 |
| Broad H | 175 / 44 / 33 / 14 / 7 | 92 / 12 / 10 / 9 / 6 |
| Broad B | 121 / 78 / 45 / 5 / 1 | 62 / 8 / 5 / 3 / 1 |
| Broad P | 3 / 1 / 1 / 1 / 1 | 1 / 0 / 0 / 0 / 0 |
| Broad unresolved | 1 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| Broad TRAIN | 375 / 236 / 126 / 22 / 11 | 178 / 38 / 23 / 16 / 8 |
| Broad VAL | 270 / 150 / 81 / 13 / 6 | 126 / 19 / 14 / 7 / 4 |
| Simple order | 363 / 248 / 123 / 15 / 8 | 168 / 39 / 23 / 9 / 5 |
| Simple T | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| Simple S and thus simple T+S | 261 / 196 / 95 / 7 / 2 | 116 / 28 / 17 / 6 / 2 |
| Simple H | 61 / 18 / 12 / 7 / 5 | 29 / 5 / 3 / 2 / 2 |
| Simple B | 41 / 34 / 16 / 1 / 1 | 23 / 6 / 3 / 1 / 1 |
| Simple TRAIN | 172 / 121 / 58 / 11 / 7 | 76 / 21 / 10 / 6 / 4 |
| Simple VAL | 191 / 127 / 65 / 8 / 4 | 92 / 18 / 13 / 6 / 4 |

Broad admission went from 341 cells to 217 with at least one eligible record on 84 faces, simple from 172 to 114 on 35 faces and simple T/S from 113 to 78 on 18 faces. These include cells with no contrasting response. In that order, losses were 11/7/4 IT non-strict, 148/78/56 ZL nonliteral, 128/78/63 different unspaced tape, 12/6/4 missing certain and 42/26/18 additional divisions. No other losses. Counts reflect first veto. No individual decision was saved.

| After nesting | Largest sheet's disjoint count | Pairs after one sheet omission | Pairs after one gathering omission | Sheets after one gathering omission |
|---|---:|---:|---:|---:|
| Broad | 4 | 33–36 | 19–36 | 14–19 |
| Simple | 4 | 19–22 | 9–22 | 4–8 |
| Simple T/S | 4 | 13–15 | 3–14 | 1–5 |

Omissions cover contributing units. The ledgers give every anonymous deletion, sorted as remaining disjoint pairs, comparisons, sheets and gatherings. Removing a noncontributor changes nothing. In simple order the dominant gathering supplies 14 of 23 disjoint pairs on five of nine sheets. The sample falls below 25 and one deletion falls below five sheets. Simple T/S already failed breadth before response access. Broad meets numerical minima but lacks the required order evidence. These are hard stops under the assigned rule.

## Photographic and editorial limits

Of the 169 panel references, 35 composite or panel forms are incompatible with this single-face design, six lack unique labels and 128 have a unique simple reference. The latter require agreement of catalogue label, canvas/service identity, single JPEG reference, unrotated request and metadata dimensions. No field certifies upright writing, all margins, complete first through last rows, absence of bleed from a facing surface or absence of neighboring material. The request's zero rotation does not establish the orientation of the original exposure.

The [location review](../BLIND_LOCATION_FEASIBILITY.md), [independent reference search](../line_attachment/LANDMARKS.md) and [custody draft](../blind_location/CUSTODY.md) supply no all-row independent key or full-frame isolation record. Prior E1130 and E1146 exposure cautions document the risk of edge slivers. E2360's catalogue discussion shows that an address can refer to a spread. Local control landmarks, central derivatives and inherited transcription boxes cannot certify the entire delivered face. No neighboring identity was investigated. All 102 candidate faces remain **unverified for delivery**, zero certified. That is an evidence gap, not a finding that all images are mixed. A documented mixed surface would independently bar that view. An independent authorized custodian would have to establish scope of the actual full derivative, orientation, completeness, neighboring surface exclusion and physical row correspondence before any exposure. None was requested.
