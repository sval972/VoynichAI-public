# E2182. Exact ceiling on borrowing the changed sign from two earlier words

## Fixed question and source

E2181 counted how often the literal replacement sign appears
in the intervening word or in either of two earlier same-role
words. The new experiment gives each admissible full line its
two intact recorded readings. It asks how high the share of
literal borrowing candidates can get across all coherent line
choices. A maximum below one half excludes the two specified
source words as literal providers for a majority of variants,
even under the most favorable admitted reading.

Read exact strict E008 derived TRAIN once per independent phase,
`results/E008/v1/converted_loci.jsonl.gz`, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
[History and candidate decision](20261118_E2182_CANDIDATE_DECISION.md).
Use the original E2170 two separate role tapes, exact physical
groups, original E1711 roles and all original page and slot
identities. A line admits the other recording only when exact
literal page/locus, ordered original slot and role geometry,
physical group and fold match. Keep the entire line unchanged
as one choice, including changes of width and q/y markers.
Other lines remain pinned to the base witness. This is a
matching line comparison; the E2175 uncertain spacing and
E2179 correction scopes are separate. No raw, protected data,
images, reused, historical or outside access. All prior exact
passes remain closed.

## Integer events and exact share

A window consists of three consecutive recorded slots on
one original same-role page tape. A qualifying variant has
equal end shapes (typed width, initial q and terminal y),
a differently shaped middle word and exactly one changed
typed sign. Let V be the count of these variants, M the count
whose new sign appears in the middle word, and A the count
whose new sign appears in either the first or middle word of
the window. Nonvariants contribute zeros. ALL retains all
original windows. WITHIN_LINE keeps the three original slots
on the same recorded literal line. A sign's literal presence
is necessary for direct borrowing from that specified word.

Use the E2170 local factor construction with exact integer
counts. Every local observation is fixed by at most three
complete line choices, and the same decision controls all
windows involving a line. Store local factor tables, exact
coherent extrema for each count and both corners. For a proposed
ratio q=n/d, optimize d times A minus n times V over every
coherent assignment. Page optima may be added because no
line choices connect pages. A nonnegative maximum means some
assignment attains or exceeds q, provided every assignment
has positive V. Use the same procedure for M.

To recover an exact maximum, bound the denominator by the
coherent maximum of V. Two distinct rationals with denominator
at most N are separated by at least 1/N². Bisect on the integer
grid of size N²+1 to enclose the maximum in a narrower cell.
Recover its unique bounded-denominator rational and verify that
the maximum integer objective at that fraction equals zero.
Also report the independent integer objective 2A−V at one half.
Extrema of different counts and ratios can use different
coherent choices. Retain zero-denominator dispositions.

## Support, decision and execution

ALL needs 1,000 original windows, at least 40 variants at the
coherent minimum in 14 groups, at least 20 changed lines in
the comparison and at least 10 groups with those changes.
WITHIN_LINE uses 400, 25, 10, 12 and eight. Replay E2181's
original variant and literal availability counts. A primary
minority ceiling requires passing ALL support and strictly
negative maximum 2A−V in both original views. A boundary
or open result remains visible. Report WITHIN_LINE separately.
This is a finite observed property with exact integer
verification. No resampling or extrapolated copying fraction.

Qualify exact fractional controls with independent exhaustive
two-page graph enumeration, both full invented paths, an
independent output reconstruction and 84 regressions. Expected
under two minutes total local analysis, 240 seconds cooperative
and 768 MiB per phase, 8 MiB uncompressed each and 32 MiB total.
Checkpoint each physical group. Preserve failures and close
unspent precise passes on failure. The individual witnesses
are related recordings. Literal availability constrains the
specified source words and supplies no writing chronology,
meaning or certified decipherment.

Verify the exact upper bound and attainment certificate with
`python -B -m results.E2182.preparation.verify_outputs`.
Add `--owned RUN_ID` for a saved invented rehearsal.
