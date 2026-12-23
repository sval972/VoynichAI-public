# E1216 — Can a causal stopping rule produce a word-end advantage?

Cycle 30 block 1. Freeze before a new kernel pass.

E1213 and E1215 found a conditional end-distance advantage on the same
interior glyphs in both transcriptions. This need not imply that the
production process first picked a length. E1185 established distinct
age states in the fitted shelf and E1186 found a narrower length law
than its matched age-independent control. Neither asked how the preceding
glyphs and two word-edge distances predict a glyph once length is known.
Test this question exactly on both of those causal stopping laws.

## Documentary laws and common measurement

Use only the exact E1184 kernel from E1186, one pass per phase. History
lookup missed the index. Manually reconcile the hash and scope using
E1184, E1185 and E1186. The kernel is an externally fitted documentary
model that includes f7. Reconstruct the E1186 occupation-matched
age-independent law from neutral-start expected local event counts.
Verify the E1186 length support and mean, and the matched flow and
absorption checks. No new source, schedule, fitted stock, paragraph START,
manuscript reading, protected data, or rerun of an old experiment.

Each process generates one word from neutral and stops via its existing
local rule. Neither gets a prescribed length. The diagnostic then
conditions on each finished length 6, 7 and 8, the lengths supported by
the source that have differing E1213 positions. Weight the three length
strata by the same normalized shelf probabilities in both laws. This
holds the length mixture fixed while retaining differences in spelling
conditional on each length. Neither law is altered at generation time.

Exactly sum the probability of each local history and emitted glyph at
each selected length and position. START and END keep the last two glyphs
and index the full conditional glyph table by distance from the start
or end. POOLED keeps only the same history. Fit these diagnostic tables
to their exact population event counts where both distances are 3–7,
including centers. Score on the differing positions only, using the
same weighting and probability mass. Report all three mean log-score
contrasts in bits per differing event, total mass, and the support and
length mix. Population full tables remove finite fitting noise and
differ from the manuscript's separable fitted tables. This is a test of
possibility and direction, not a comparison of effect sizes or adequate
free manuscript generation.

Each law reproduces the directional signature if END over START and
POOLED each exceed .005 bits/event. Retain both flags and their joint
outcome `BOTH`, `SHELF_ONLY`, `AGE_FREE_ONLY`, or `NEITHER`. A pass for
either causal law demonstrates a counterexample to the inference that
this direction requires prior knowledge of final length. A miss says
only that these particular neutral-start laws fail the diagnostic.

## Correctness and bounds

Use rational probabilities and joint event counts. Logs are evaluated
in floating point after the exact ratios. Verify that event masses sum
to the correct length mass at every position, including stops. Check a
finite fixture by exhaustive word enumeration, tie and support behavior,
matching length weights, normalization and score arithmetic. Audit with
an independent flow reconstruction and alternate dynamic sums, compare
all exported aggregates and decisions. Forecast under one minute per
phase, at most 16 MiB. Caps 600 seconds and 128 MiB. Preserve partials
and retire unused passes after failure.
