_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2417 | Letter placements ranked IT’s recorded choices at doubtful ZL divisions


## What was compared

ZL is a transcription that records some divisions as doubtful. IT is an earlier transcription with a different editorial history. For two doubtful sites on different lines of the same face and photograph, IT kept one division and omitted the other. We asked whether the two letter rectangles were farther apart at the kept site. We used the right rectangle’s left edge minus the left rectangle’s exclusive right edge. All overlaps and zeros counted. A larger separation earned one point, equal values half, smaller zero. We averaged comparisons within each physical sheet, then weighted sheets equally.

**All 382 admitted sites were inside mapped words.** Each parent word therefore supplies the same rectangle on both sides of a site, and the specified word-box comparator ties on every comparison. We knew this before scoring. The gain measures performance above a constant tie. It cannot establish improvement over varying box geometry or freedom from the placement rule behind those boxes.

## Single decision

|Frozen requirement|Observed|Result|
|---|---:|---|
|Trace credit at least 0.65|0.739776|Pass|
|Improvement over boxes at least 0.05|+0.239776|Pass|
|Trace above 0.5 under every sheet deletion|Minimum 0.724468|Pass|
|Improvement positive under every sheet deletion|Minimum +0.224468|Pass|

The second check follows from the first in this population. The two deletion checks coincide. The 18 deletions gave trace credits from 0.724468 to 0.758971. Trace separation tied 34 times and the box comparator 935 times. Paired resampling of whole sheets 2,000 times gave descriptive 95% ranges of 0.635816–0.838849 for trace, 0.500000–0.500000 for boxes and +0.135816–+0.338849 for the difference. These ranges describe variation over the admitted sheets. They do not address shared acquisition, editorial history, dependence within a gathering or missing sites.

[Every sheet, omission, original split, class and trust category](trace_separation/TABLES.md) · Full summary · Independent audit

## How much evidence is there?

The 935 comparisons are highly repetitive. They connect 535 distinct pairs of recorded lines and permit at most **88 pairs without reusing a line**. Quire 20 supplies 70 of those 88 and 866 of the 935 comparisons. Four sheets contribute just one comparison each, all wins. Together those four carry 4/18 of the weight. Several large sheets have much lower credit, including 0.413462 on 52 comparisons and 0.511765 on 170. A single-sheet deletion cannot address that combined dependence.


Of 699 nested doubtful sites, the map admitted 235/441 IT-kept and 147/258 IT-omitted. All 317 other sites lack known mapped class. The [loss table and provenance](trace_separation/LINEAGE.md) distinguish ordinal failures, uncertain photo eligibility and other losses. Of 1,591 opposite-choice same-face comparisons on distinct lines, **656 involved unadmitted sites**. None was a known cross-class comparison. Admitting hypothetical extra pairs with arbitrary credit could put the equal-sheet mean anywhere within the conservative outer bounds 0.410–0.822 on currently represented sheets, or 0.273–0.881 allowing up to nine further sheets. [Derivation and limits](trace_separation/MISSING.md). The observed result applies only to the admitted frame.

## Why the next question must be independent

Credit Ryan Allen, [Voynich glyph map](https://ryanallen.com/voynich/glyph-map.html), ryanallen.com/voynich, CC BY 4.0, 22 November 2026 snapshot. Its identities come from ZL 3b and initial boxes from the Voynichese Project. We could neither verify nor exclude IT influence on those sources. Conditioning on a doubtful mark holds that flag fixed but still leaves glyph identities, shape, crowding, placement rules and selection free to vary. A separation between attributed rectangles can coexist with intervening ink. Overlapping projections need not touch.


## Custody and reproducibility



**Closed. The attempt is spent.** To reproduce the appendix from aggregate records alone, use `python -I -B -S -X utf8 tools/trace_tables.py`. No relaunch, alternative score, correction, significance claim or rating change.
