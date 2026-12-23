# E2037 — Input-specific replacement fragments on held short words

## Source, positions and units

One new producer and one new auditor pass on the E008 derived
strict TRAIN archive at SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
Reconcile source history with the authored records and leave prior
passes closed. Use E2029's literal pages, original roles and
indices, complete good-parity frames and separate typed/canonical
maps. Restrict both unit representations to the corresponding
other-fold familiar vocabulary. Use neither protected input nor
results, older archived result bodies, external sources or images.

For the original cross-line, different-role page-parity pairs,
verify 30,633 and 220,169 opportunities. The replacement-only
event counts must be 699/1,043 and 4,712/6,694. Across those
events identify the shorter observed word in the current map.
The forecast is conditional on that word, the known fact of a
replacement-only relation, the two original line roles, and the
longer word's joint typed and canonical widths. The longer spelling,
which actual site changes, and the replacement fragments are hidden.
Use the full set of legal longer candidates in the fold vocabulary.
Length direction does not claim temporal direction.

An alignment site must preserve the whole prefix and suffix when
replacing a single input unit with two output units. Enumerate all
such sites. The event graph already excludes every pair with a
legal single insertion. Keep every possible site, including
distinct positions with the same fragment pair. Use their average
in both fitting and prediction. The models assign probabilities
to full longer words, summing to one within each choice set.

## Matched word forecasts

BASE weights each eligible longer spelling by the original E1971
complete local law in its original role, using the held target's
opposite-parity donors. The same exact packed word law and candidate
set underlie every model. Its marginal probabilities retain the
actual sensible fallback when a local donor role is absent.

Fit a single replacement fragment table in groups outside the
target physical-group fold and on the same page-parity cross-role
event definition. Share counts across original roles. Divide
each observed pair's count evenly among all matching sites.
For each queried shorter word subtract every table contribution
from that exact shorter word in those other folds. This keeps rule
fitting from rewarding memorization of that short form, which
continues to be available as the supplied source at forecasting
and to the underlying word law.

OUTPUT multiplies BASE by an output-fragment probability at each
possible site. Estimate it by fractional occurrence counts with
one total uniform pseudocount across the fold graph's possible
output fragments. PAIR estimates the output distribution separately
for each possible replaced input unit. For each input, add 20 times
the OUTPUT probabilities to the corresponding fractional counts.
The two site-dependent weights are averaged across all valid sites
of a candidate, then each complete set of weights is normalized
against BASE. Inputs absent from the rule table back off exactly
to OUTPUT. All three models receive the same short spelling,
candidate widths, donor input and known stock.

## Frozen decision and engineering

Retain exact event multiplicities and all choices. Primary score
uses events with at least two possible longer spellings. In each
witness and map require at least 100 such events in 20 physical
groups. Require at least 50 events in 15 groups whose complete
PAIR and OUTPUT probabilities differ. Include unchanged
predictions within the supported primary cohort. Report whole
group equal weights after pooling counts and logs within group.
One-candidate events are descriptively preserved throughout.

A model wins if it exceeds BASE and the other fragment model by
more than .01 bits per choice at the mean and every single-group
deletion, with both group ranges wholly positive. Draw 2,000
fixed-fit physical-group resamples per contrast, seed 2037000
with +100 for IT and +10 for canonical. Offsets 0–3 cover
OUTPUT/BASE, PAIR/BASE, PAIR/OUTPUT and OUTPUT/PAIR. Only all four
panels supporting the same winner give INPUT_SPECIFIC or
OUTPUT_ONLY. An unsupported panel yields UNASSESSABLE, other
results OPEN. No choice of secondary outcome rescues the joint
rule. A score improvement is conditional on a supplied related
word, and cannot identify its reading or historical operation.

Qualify both independent site masks, fixture counts and literal
ambiguity, a planted table with misleading excluded contexts,
missing-family fallback, complete invented producer and audit, real
receipt schema and relevant scientific regressions. Both actual
phases use the frozen dispatch with source access blocked in its
preflight. Checkpoint each fold and group. Hard cap 600 seconds
and 768 MiB per phase. Cap decoded result at 8 MiB and progress
at 1 MiB per phase. Preserve original failures and retire unopened
passes under the no-retry rule. Final verification uses only
new result and receipt files.
