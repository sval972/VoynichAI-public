_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1292 — Do earlier-page variants improve prediction in known writing?

4 November 2026. Cycle 44 block 2 decision and prospective protocol.

If ordinary text can show predictive gain from related spellings
beyond exact reuse, a positive Voynich result alone cannot
discriminate a special production mechanism. A historical miss
would constrain this one control. It could reflect the source,
edition, vocabulary support or observation differences. E1251
examines abbreviation retention and E1265/E1280/E1281 examine
ordering and cuts. Their comparisons stay closed. Park additional
native tilts and protected transport while this control is open.

Use only E013's aligned-record and conservative-run archives,
one pass per source and phase. Reconcile bounded history misses
through E013, E1251, E1265 and E1280. Verify 59,158 accepted pairs,
4,068 exclusions, 11,347 runs and 123 pages. Retain FAC and DIPL
as separate readings. Preserve original codepoints and page
folds. No new source, raw XML, image, protected or native text.

Admit runs with every word at most 65 codepoints in both readings.
Do not form a boundary across runs. Order the recorded line
identities on each page by first accepted record. Score only
noninitial words within a run. Donors come from recorded lines
strictly before the immediately previous recorded line on that
page. No claim of physical consecutiveness is made. Require both
target lengths at least three. A donor must have the target's
length separately in both readings. Donors share record IDs
across readings, as do targets and their boundary tokens.

Fit the E1291 family of stopped spelling laws off-page, by fold
and reading. Reuse the E1200 joint top-22 training codepoints
per fold and one OTHER bin. Map the remainder to OTHER for model
fitting. Only original codepoints represented individually may
occur in a scored target, preceding boundary or donor. OTHER in
the probability space then always counts as a mismatch for these
donors. Keep all excluded counts. Uniformly weight at most 48
donor occurrences, selected by stable SHA256 rank of record ID.
Score at most 16 aligned targets per page using the same rank.
These bounds are independent of match outcomes.

Compare normalized BOTH (exact plus one- or two-codepoint
variants) and EXACT at the fixed E1291 maximum multiplier of two.
Report all other law contrasts descriptively. Require 300 paired
targets on 25 pages, with at least 20 targets and eight pages per
match category in each reading. Before fitting require at most
90,000 distinct donor/context queries across both readings.
Otherwise retain support and stop. With 2,000 paired page draws
and seed 1292000, call HISTORICAL_VARIANTS_ADD if both means exceed
.01 bits and both lower bounds exceed zero. Opposite signs give
HISTORICAL_VARIANTS_HURT. Both intervals within ±.01 give
WITHIN_HISTORICAL_MARGIN. Otherwise UNRESOLVED. No rescue grid.

Producer and auditor use weighted forward and labeled backward
probabilities. Qualify fitting and normalization on owned data.
Expected under two minutes and 16 MiB per phase. Hard limits 300
seconds and 32 MiB per phase. Retain partials and retire unused
passes. This single readable manuscript calibrates the diagnostic,
with different line support and codepoint units from E1291. A
direct difference in gain would require common-support analysis.
