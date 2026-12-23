# E1213 — Which word edge better predicts interior spelling?

Cycle 29 block 3. Freeze before any new input pass.

E1198/E1199 found that counting grouped glyphs from the start helps spelling
prediction. E1203 compared grouped and literal prefix counts and found no
joint winner. E1204/E1205 found a position gain even with spaces and counts
hidden. E1187 tested the stopping rule for last words in a line, and E1212
closed at a line-link support gate. None of these outcomes tells us whether
the interior signal is better organized by progress from the word onset or
by proximity to the word end. These are different predictors of the same
glyph when word length is supplied. This study opens no earlier clock grid.

## Fixed rivals

Supply the grouped length of each word and the original first word of each
line. Retain the usual left-to-right context of the preceding two grouped
glyphs for all predictions. The two clocks are START = i and END = L+1−i
for one-based index i and supplied word length L. END does not see any
future glyph identity. It does use the supplied length. POOLED uses only
the two previous glyphs. A production rule conditioned on onset distance
predicts START should win; an explicit length-conditioned rule keyed to
distance from the end predicts END should win. Both can show an advantage
over POOLED without separating the rivals.

Use the same E1203 separable conditional emission fitter and pooled prior
with four pseudo-visits per address. The prior uses all interior fit events
with two preceding glyphs in the word. Both rivals fit the same events with
START and END in 3–7, each with five strata, using the original physical
group folds. The fitting window is reflection-symmetric at each word
length. Score only events in the intersection where the clocks disagree.
All other glyph probabilities are common and omitted from the difference.
The sample selection uses position and supplied length, not the target
glyph. Stopping and word lengths are not predicted in this comparison.

## Outcome and scope

Before scoring require 600 differing targets and 20 groups with at least ten
per witness, preserving every line and exclusion. A START or END advantage
requires the same clock to beat both rivals by more than .005 bits per
differing target with lower paired range above zero in both views. Otherwise
UNRESOLVED, or UNASSESSABLE_SUPPORT if either gate fails. Use equal physical
group weights, 2,000 paired draws and the existing E1203 seeds 1203000/1.
Retain all signed contrasts and their whole-tail contributions. No fallback
subset or new position grid. A winner would identify a useful conditioning
coordinate, with no implication of a historical counting operation, physical
glyph identity, language, or meaning.

Use only the exact E1165 ZL and IT derived TRAIN frames, one pass per
file and phase. Hash lookups missed the index. Reconcile sources through
E1165, E1182, E1203 and E1211 records, preserving original physical folds,
admission and f2/f7 exclusions. No external material, raw text, image or
protected input. Audit independent clock reconstruction from stop positions,
identical fitting totals, likelihood arithmetic and every paired draw.
Qualify reflection, center and unmatched targets, segmentation boundaries,
same training events and decision logic on invented data. Expected under
one minute per phase and 16 MiB. Caps 600 seconds and 128 MiB. Preserve
partials and close the passes without retries.
