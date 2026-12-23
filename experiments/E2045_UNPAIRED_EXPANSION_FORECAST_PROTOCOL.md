_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2045 — Exact expansion forecasts from written spellings alone

## Archive and separation

Use one producer and one independently implemented auditor on
the existing derived E013 paired historical archive, with SHA256
`3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d`.
Reconcile its literal hash history with the original source
identity and authored E2036, E2039, E1989, E2009 and earlier
Wormianus, Karl Gunnar Johansson, Menota 0.9.9, CC BY-SA 4.0.
Scope covers the new derived comparison only. Preserve earlier
passes and exposures. No native Voynich material, raw source,
external source, protected corpus or old result body enters.

Use all accepted page events with the existing historical page
fold function from E1989 and E2009. The fit takes a projection
containing only the distinct written form for each fitting page.
Score other-page cases with a documented exact one-to-two
replacement span, retaining the original codepoints. Supply the
shorter recorded spelling and position of its mark. The change
direction, single-unit input and two-unit output width are
therefore known. Reveal the true expanded pair only to the
held scoring path. Both forms occupy one archived occurrence.
Preserve source counts, written-only fold hashes and original
row identities by registered keys.

## Matched candidate laws

For each shorter fitting type and position, count written longer
types with equal literal prefix and suffix outside an input
length one and output length two. An allowed replacement has
both new units different from the original short unit. A
single deletion in the longer form would otherwise require
one of those two units at the original short position. The rule
therefore selects exact replacement-only sites. Each direction
has a unique local site. Include matching contexts with a
pure insertion in the opportunity count, with their output
pairs excluded from allowed labels.

For fixed short width, marked index and short unit, let
(C(ab)) be the count of candidate matched written pairs for
output (ab). Let (D) be the count of all matching longer
written contexts. Subtract the queried short type's own
contribution to both quantities if the exact type occurs in
the fitting vocabulary. The written occurrence still contributes
to ordinary written fragment frequencies. Let (c(ab)) be the
ordinary count of (ab) at the same longer width and index and
(N) the total number of longer types at that slot. The
exchangeable expectation is (E(ab)=D c(ab)/N).

The finite output alphabet comes entirely from fitting written
forms. Labels are all ordered pairs of its units excluding the
short unit and one explicit OTHER for pairs containing an
unseen output unit. Give every label equal positive smoothing
of one total pseudocount across the complete allowed set
of size (S). Forecast BASE with weight (S c(ab)+1).
If the exact width/index cell is empty, use pooled written
pair counts with zero matching exposure and zero candidate counts.
Multiply BASE weights by ((4+C(ab))/4) for RAW. Multiply
by ((4+C(ab))/(4+E(ab))) for ADJUSTED. Normalize all three on
the same label set. Missing written pairs have only the smoothing
weight and no tilt. Preserve complete support analytically for
unseen pairs. A tie or a best OTHER gives abstention in literal
top-one accuracy. Allow OTHER as a scored category and retain
its separate case count. Audit producer short-to-long context
lookup against an independent long-to-short join.

## Assessment and execution

The primary test is ADJUSTED minus BASE in bits per marked
occurrence on all 9,231 E2039 exact cases after the within-fit
query-type subtraction. Keep a separate test panel whose
queried written type is absent from the entire fitted written
set. RAW versus BASE and ADJUSTED versus RAW are secondary
contrasts. Preserve all support, top-one correct, wrong and
abstention counts, and out-of-alphabet outcomes.

Weight page-event groups equally after averaging within each
page. Require at least 100 cases across 25 pages and at least
100 forecast-responsive cases across 25 pages. For the two
base contrasts, a response means a nonconstant tilt in the
competing law. For the secondary direct contrast at least one
of the two tilts must respond. Use 2,000 fixed whole-page
resamples and all page deletions. Base seed 2045000 for the all
case panel and 2045010 for absent types. Offsets 0, 1 and 2
follow ADJUSTED/BASE, RAW/BASE, ADJUSTED/RAW. A reliable
positive or negative effect needs the mean and every deletion
beyond ±.02 bits in its direction and the interval on that side
of zero. Equivalence requires the entire interval and deletions
inside ±.02. Keep open and unsupported cases. Only the all-case
ADJUSTED versus BASE verdict sets the primary decision.

Qualify exact probabilities, independent fits, known planted
output, chance-level adjustment, leave-type equality, complete
label support, unknown output and both full invented paths.
Local CPU only. Up to 420 s and 768 MiB per phase, at most
4 MiB decoded output and 1 MiB progress. Checkpoint each
fitting fold and scored page. Preserve original failures and
partial results. Retire unused native passes on errors and do
not retry native intake.
