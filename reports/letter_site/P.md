# P · What the two editions could support

22 December 2026. [Scope and provenance](MNO.md) · O masked receipt · [inventions](../../tools/letter_strips.py). No observed marker position or physical image entered the comparisons. No new study.

|Question|Support|Identified quantity|Alternative or missing evidence|
|---|---|---|---|
|G · Do the selected disagreements cluster?|119 strict, 103 doubtful|Strict equal-sheet difference −0.99 pp. [No joint flag](../E2446_LETTER_SITE_DECISION.md).|Five strict discrepancies and selection. Independent lineage needed to interpret.|
|K · Can a gap's two letters be tracked through one deletion?|66 possible one-deletion rows|2,917 invariant letter adjacencies. [Capacity only](KL.md).|A second edit can mimic one and change identity. Need the actual correspondence history.|
|O · Are there two comparable graphic fields?|171 eligible rows with both fields, 143 single pairs|Counts of supplied tags only.|Common conversion and word-boundary conventions. Independent entry histories and physical line anchors unknown.|
|P · Can a space alone identify a drawing?|Eight invented obstacle sets per identical writing row|At most one of eight uniform sets guessed correctly from the row alone.|Need independent obstacle visibility, full line coordinates, and a defined left/right anchor convention.|

## O · Coverage

Fresh guarded IT/ZL ordinary addresses only, certified 47 TRAIN and 27 released VAL. No previous responses. Two parsers agreed on presence, multiplicity, uncertainty, eligibility and equality of the erased strings. The invented tests included changing ordinary divisions, one-sided marks, missing partners, interior, adjacent and terminal tags, vertical ambiguity, uncertain letters, electronic wrapping and linked fragments. The invented-only helper calculating offsets accepts only a fictitious test page. Real records were never compared by position.

|Panel|Marked in either|Same plain letters and valid|Both marked|Single in each|
|---|---:|---:|---:|---:|
|All|388|179|171|143|
|TRAIN|243|113|106|88|
|Released VAL|145|66|65|55|
|Sheets|35|30|28|24|
|Gatherings|14|12|11|11|
|After deletion of any incident sheet|346–387|156–179|148–171|124–143|
|After deletion of any incident gathering|308–384|132–179|124–171|101–143|

Union counts were 11 IT only, 12 ZL only and 365 both. First failures were 14 IT integrity, 14 IT letter quality, 6 ZL annotation, 109 ZL letter quality and 66 unequal letters. Overlapping issues include 14 ZL integrity and 123 ZL letter quality. Of retained records 8 were ZL only, one had single IT and multiple ZL, three the reverse and 24 multiple in both, in addition to 143 single pairs. Of the latter 88 have definite ordinary spacing and 55 have ZL spacing doubt. No independent authorship inferred. The receipt contains counts by split, multiplicity (2 means at least two), sheet, gathering, quality and omissions. A missing key in an event counter denotes zero.

## P · Invented counterexamples

Consider four equally spaced identical writing blocks and three intervening lanes. Put an obstacle above any subset of lanes, including none. All eight arrays give exactly the same writing band. An observer given that band alone cannot distinguish even a single known candidate obstacle from a genuine no-match with equal prior probabilities (best accuracy 1/2). For all eight equiprobable sets, visibility of k lanes gives best exact-set accuracy 2^k/8. No whole set is certain until all three are visible. A rule requiring certainty must abstain otherwise. A repeated two-block crop can look identical at two distinct locations, even showing the obstacle.

Suppose the four blocks instead encode 1, 4, 1 and 2 letters across 29 columns. Proportional rounding at lane centers 6, 14 and 22 gives indices 2, 4, 6 against actual 1, 5, 6. Independently anchoring either side of the four-letter block with equal probability gives exact agreement only half the time even if the observers see the same obstacle. Conversely shared conventions could force agreement without separate localization.

Pure planning arithmetic on 143 hypothetical opportunities with retention p per observer gives expected paired coverage 143 p² under independent missingness, or 143 max(0,2p−1) to 143 p with unrestricted dependence. At .8 this means 91.52 versus 85.8–114.4, at .5 it means 35.75 versus 0–71.5. Visibility-related abstention can also select easy cases. These are sensitivity examples, not performance estimates.

## Restart

K and O intake and L challenge are spent. From root, `python -I -B -S tools/letter_capacity.py test`, `python -I -B -S tools/letter_books.py read`, `python -I -B -S tools/letter_book_audit.py`, `python -I -B -S tools/letter_marks.py test`, `python -I -B -S tools/letter_strips.py`. No assigned real comparison remains. Continue with external documentation only at Q.
