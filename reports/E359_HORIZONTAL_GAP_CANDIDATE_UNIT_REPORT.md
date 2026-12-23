_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E359: printed gaps work, handwritten gap candidates remain unreliable

The audited geometric method passes the printed-reference prediction and fails the first handwritten word's seven-candidate prediction. The first handwritten window produces 18, 1 and 1 candidates at thresholds 100, 130 and 160 under primary eight-neighbour connectivity, rather than seven throughout. Five of six certified reference words mismatch expanded length at every primary threshold. No candidate partition is certified as letters.

## Frozen method and full primary results

All six whole printed-band records and all 54 historical ink/background records were processed without new pixels, views, sources, changed thresholds, morphological operations or lexical boundary fitting. Columns occupied by components of area >=12 are grouped into maximal contiguous runs. Every empty column separates runs. All smaller components remain explicitly accounted for and unchanged in their source ledgers. This is an exploratory method registered after E357/E358, not independent discovery evidence. [Protocol](../experiments/E359_horizontal_gap_unit_protocol.md).

| Window | Expanded reference length | Candidates at 100 | At 130 | At 160 | Robust mismatch |
|---|---:|---:|---:|---:|---|
|Printed band|23|23|23|23|No|
|Ink 1|7|18|1|1|Yes|
|Ink 2|2|3|1|1|Yes|
|Ink 3|9|9|3|2|No|
|Ink 4|5|7|2|1|Yes|
|Ink 5|6|8|3|3|Yes|
|Ink 6|6|5|3|2|Yes|
|Ink 7|Unknown|4|2|2|Not assessed|
|Printed blank|0|0|0|0|No|
|Ink blank|0|0|0|0|No|

The printed runs are specific to the 23 component owners in order under all three primary settings. The historical counts vary substantially with threshold. A match for ink 3 at threshold 100 is a numerical match, not a checked nine-letter partition. Ink 7's unknown ending and reference length remain unknown; neither its candidates nor the blank controls are removed. All four-neighbour sensitivity results, intervals, component associations, candidate boxes, gap widths and small-component accounting remain in the [full ledger](../results/E359/v1/summary.json).

| Gate | Audited result |
|---|---|
|G1 unchanged sources/settings/uncertainty|PASS|
|G2 fixtures and independent exact arithmetic|PASS|
|G3 printed runs specific to all 23 owners|PASS|
|G4 at least one robust handwritten/reference mismatch|PASS; five of six|
|G5 first handwritten word yields seven candidates throughout|FAIL|

## Audit, inference and limits

Eight scientific fixtures pass. A separate interval-union oracle verifies contiguous projection directly from every component's pixels and reconstructs all candidate spans, memberships, gaps and counts without production projection imports. All 60 records, 2,725 components, 299 candidate units and 350,342 foreground membership entries match. The producer's pending G2 record remains unchanged; the auditor gives its final grade separately. [Validation](../results/E359/v1/independent_validation.json).


Horizontal overlap can group detached pieces but can also join several signs through a bar or other overlapping ink. The observed counts establish that this exact geometric rule is insufficient to certify the selected handwritten units. They do not establish whether the cause is abbreviation, damage, noise, stroke topology, overlapping signs or window placement. No threshold is adopted after seeing the outcomes; the fixed gap method is closed. E357/E358 and the source-corrected reference remain unchanged.

## Plain-language explanation

**Question.** Can vertical spaces separate the actual symbols more reliably than counting ink blobs?

**Approach.** We grouped ink wherever its horizontal positions overlap or touch, without looking for word-shaped answers. Afterwards we compared the group counts with the supplied historical reference.

**Findings.** This works on the clean printed alphabet. It fails badly on handwriting: the same first-word window changes from 18 groups to one as the fixed darkness setting changes.

**Limitations.** A gap group can contain several letters or only part of one. A matching count does not prove that the boundaries are right, and abbreviations can make written signs differ from expanded letters.

**Next step.** Inspect a mechanically selected known historical word and the supplied printed key at their available resolution, recording explicit uncertain sign boundaries and mark roles. Do not tune spacing to recover the desired word.
