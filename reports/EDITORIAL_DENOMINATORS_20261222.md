_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Editorial coordinates and design denominators · 22 December 2026

Static closeout only. All decisions stand. Paths below are relative to the project root.

## What E2447 could have disagreed about

**Marker position could differ. Marker category was fixed.** In `tools/letter_marks.py:19–41,53–65`, an aligned interruption becomes a period for checking internal placement. Removing periods and commas then gives the comparison string. Vertical marks, invalid or linked/truncated rows, improper locators, unsupported annotations, malformed paragraph tags, nonplain letters or empty pieces fail. `tools/graphic_mask.py:28–88,143–149` joins same page and original number with matching P0/P1 type and locator, checks provenance, compares joined segments independently and requires no issues and one mark per edition. Ordinary cuts, numbers of segments, paragraph roles and marker indices need not match. The position calculation in `tools/graphic_agreement.py:30–33` counts plain letters *before* the mark. Even with identical ordinary boundary locations in the parsed segments, a different boundary can carry the tag.

Minimal invented case with otherwise identical valid P0 metadata and no other tags. Three letters are necessary to allow two internal positions. This standalone check covers the relevant syntax subset only.

```python
import re
def toy(s):
    if s.count('<->') != 1:
        return None
    t = s.replace('<->', '.')
    if not re.fullmatch(r'[a-vxyz]+(?:[.,][a-vxyz]+)*', t):
        return None
    return re.sub('[.,]', '', t), len(re.findall('[a-vxyz]', s.split('<->')[0]))
assert toy('a<->bc') == ('abc', 1)
assert toy('ab<->c') == ('abc', 2)
assert toy('a<->b.c') == ('abc', 1) and toy('a.b<->c') == ('abc', 2)
assert all(toy(x) is None for x in ('<->abc', 'a.<->bc', 'a<~>bc', 'a<->b<->c'))
```

[O coverage](letter_site/P.md#o--coverage), [admission](graphic_site/AB.md), [limits](graphic_site/EH.md) and [decision](E2447_GRAPHIC_RECORDS_DECISION.md#L22) distinguish two paths. Of 388 marked addresses, 297 were double singles and 143 passed. Separately 179 of 388 passed quality and erased-letter equality, 171 had both fields and 143 were double singles. The 154 excluded double singles have **no separate marker-blind alignment result identified** in these summaries. The 66 first failures for unequal letters refer to the union. Counts of failure reasons and multiplicity do not locate the missing correspondences. Even a hypothetical binary completion ranges from 143/297 to unity. A union-wide unique index is undefined. With every selected indicator one, every nonempty deletion retains mean one under raw or equal-sheet weighting. The 24 sheet and 11 gathering checks verify surviving support, adding no independent successes.

## Denominator index

- [E2441 admission, line 5](space_budget/A.md#L5). IT 522 pairs on 71 distinct centers and 32 sheets. ZL 213 on 34 and 16. Centers can recur.
- [E2443 artificial controls, lines 11–16](E2443_EARLY_DECISION.md#L11). ZL false calls out of 60 per law were 1 independent, 3 opening propensity, 1 opening and shape. Opening propensity gave IT 4 and joint 1. Limit 3 per reading.
- [E2445, lines 28–35](E2445_EXCLUSIVE_DIVISIONS_DECISION.md#L28). Zero strict adjacent links. Doubt permits 0–33 exclusive IT/ZL cut pairs one offset apart (24 left, 9 right at maximum). Each completed reading fixes its links, none survives all resolutions. At 33 links the highest uncertain coverage is 66/150. The minimum discordance denominator 87 cannot be combined with that maximum. No movement established.

## What the sheets certify

[E2448, line 45](E2448_ATTRIBUTION_SUPPORT_DECISION.md#L45) indexes the published design counts in `attribution/all.json`, `direct` offers IHP, IHT, IBH, LAB and H35. Counts below are sheets/gatherings per occupied profile. Carriers overlap.

|1AH|1AP|1AT|2BB|2BH|2BT|3AS|3BH|3BS|5BH|
|---|---|---|---|---|---|---|---|---|---|
|23/9|3/2|1/1|5/1|3/3|1/1|1/1|1/1|6/1|1/1|

[Text-only supports](attribution/DISJOINT.md#L13) use 1AT on q1-1 and 2BT on q13-2. [Source ledger, lines 7–9](collation_audit/SOURCES.md#L7) traces working membership to Layfield and Davis §32 Table 5 and regular nesting. [Yale Conservation and workshop account](FACING_PARCHMENT_SURFACES.md#L14) document general physical examination. No cited assignment-specific examination was identified here linking each text-only contribution through foliation, conjoint mate and sewing to its stated sheet. [Separation](collation_audit/EXAMPLES.md#L11) can rely on distinct gathering membership under the adopted map even where precise parchment identities lack independent verification.

Replay only the invented check from the project root in PowerShell.

```powershell
python -I -B -S -c "from pathlib import Path; exec(Path('reports/EDITORIAL_DENOMINATORS_20261222.md').read_text(encoding='utf8').split(chr(96)*3+'python')[1].split(chr(96)*3)[0])"
```
