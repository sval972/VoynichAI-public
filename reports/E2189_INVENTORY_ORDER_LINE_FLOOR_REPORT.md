# E2189. Unfamiliar order survives both intact readings in IT, with ZL unresolved

## Plain-language summary

Two transcriptions give different spellings on some matched
Voynich lines. We let each complete line take whichever
recorded spelling gave the smaller benefit from looking back
two signs when arranging a word's exact sign inventory.
The models stayed fixed. Changing a spelling could also change
whether it was unfamiliar or had more than one possible order,
so we kept track of the eligible word counts under each choice.

The least favorable conditional-order gain remained positive
in IT. ZL had a positive least-favorable point estimate, but
its range crossed zero. Prediction of the sign inventory and
complete word middle remained better with longer history
under either reading in both transcriptions. This keeps the
two sources of the spelling advantage distinct and limits
the joint robustness claim for order. Next test a different
question about whether relationships between complete words
can be learned from other pages as predictive transitions.

## Frozen bounds

Original E2110 fits use the other four physical folds.
Every changed query line can take its other intact version
only with matching original slots, page, role, group and fold.
Width, marker, membership and actual mobile candidate sets
are then recomputed for that whole reading. No mixed
word-by-word alternatives are permitted. The count frontier
finds exact extreme sum/count ratios for each group and
component. Different components can reach their bounds at
different complete-line choices.

| View and component | Coherent word counts | Groups | Worst mean [range] | Best mean |
| --- | ---: | ---: | --- | ---: |
| ZL unfamiliar order | 779–802 | 41 | +.083 [−.018, .181], open | +.154 |
| IT unfamiliar order | 1,631–1,654 | 45 | +.277 [.160, .394], positive | +.303 |
| ZL full order | 936–959 | 42 | +.066 [−.113, .212], open | +.130 |
| IT full order | 2,117–2,137 | 45 | +.259 [.126, .382], positive | +.282 |
| ZL unfamiliar inventory | 779–802 | 41 | +.493 [.289, .692], positive | +.584 |
| IT unfamiliar inventory | 1,631–1,654 | 45 | +.763 [.542, 1.008], positive | +.812 |
| ZL unfamiliar complete | 779–802 | 41 | +.608 [.370, .831], positive | +.705 |
| IT unfamiliar complete | 1,631–1,654 | 45 | +1.050 [.805, 1.338], positive | +1.105 |

Values are equal-group bits per eligible word, with
2,000 fixed group resamples, .02-bit and all-deletion
guards. All frozen supports pass. The primary changing-line
counts are 113 in 29 ZL groups and 100 in 27 IT groups.
Every group with any eligible reading has a positive
minimum count. The least-favorable primary deletion
is +.067 in ZL and +.247 in IT. The open ZL group
range prevents the joint positive primary.

The original unfamiliar order estimates reproduce E2110
at +.131 and +.287. ZL's all-alternate corner is +.106
with a range crossing zero. The separately optimized
worst ZL estimate is +.083. The point falls without
implying a negative effect. Original fits are fixed
to their own witness training records. Unknown readings,
different fits and adaptive selection uncertainty remain
outside the allowed choice set. The two witnesses share
the manuscript and sources. No language or reading follows.

## Verification and closure

Classify OPEN_OR_MIXED. Both precise strict E008 phases
close. An independent per-line slope-root method reproduces
the count-frontier extrema. Integer reachable-count bitsets,
attaining sums/counts, ratio certificates and group
inference all verify. The native audit differs by at most
4.370 × 10⁻¹³. Producer and auditor took 8.139 and
8.250 seconds. Both full invented role paths, 216 exact
finite frontier checks and 84 tests passed before actual
use. No protected data or certified intermediate breakthrough.

[Protocol](../experiments/E2189_INVENTORY_ORDER_LINE_FLOOR_PROTOCOL.md) ·
Closure
