_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1622 — Project literal repeated signs through the existing grouped units

## Fixed input and exact trace

Use only the exact E008 derived TRAIN conversion and saved spans,
once per phase. The bounded checksum lookup is reconciled through
E008, E1588 and E1613–21. Validate source hashes, roles, folds,
contiguous complete spans, atomic IDs and original conversion identity.
Keep both strict witnesses separate. No E1621 payload, original
transcription, protected text, images, external input, conversion

Reconstruct all E1621 literal i/e runs with original first word
omitted, no enclosing length restriction and every nonempty
lowercase ASCII retained word. Reconcile totals with the authored
E1621 result on all strict lines and on the exact 441 shared tails.
Find the complete ordered set of source spans intersecting each run.
First label any span that crosses the start, end or both literal
edges. Otherwise label fewer grouped units than literal signs as
PURE_GROUPING. If every original position has its own unit and all
codes are identical, label ONE_TO_ONE. Otherwise label DISTINCT_CODES.
Keep every exact span index, boundary and code in the result. These
are codepoint offsets and encoding relationships.

## Fixed representation decisions

For each sign and full view examine all literal runs of length at
least two. The paired calculation requires identical literal position
in both complete-tail recordings. A paired loss or preservation
requires both conventions to make the same binary decision about
one-to-one repetition. Disagreement remains distinct. At least
100 repeated runs in 15 groups must enter each of the three cohorts.
If at least 90% of repeats lose one-to-one status in all cohorts,
label LITERAL_REPEAT_MOSTLY_LOST_IN_GROUPING. Apply the same
criterion symmetrically for preservation. Otherwise mixed or support
nonpass. This census uses pooled ratios and includes group breadth.

Separately reconstruct maximal runs of any exact grouped code
whose observed literal expansions in that full witness consist
solely of the single sign i or e. A grouped code with an alias
is not interpreted as a singleton. Count all runs of eligible
codes directly in the grouped string, with full-view and
shared-tail counts kept separately per witness. Use E1621's
fixed-duration moment diagnostic and support gates of 200/20
and 120/15. Use its nearest-rank group resampling rule at
1622000 plus twenty times witness index, five times sign index
and zero or one for full and shared cohorts. Report all results,
even if absence of repeated grouped codes makes the moment zero.
This secondary check uses a different observable and cannot
replace the literal E1621 result.

Qualify exact interval tracing with independent codepoint ownership,
pure grouping, every edge crossing, aliases, repeated codes,
paired identities and support refusal. Verify actual gzip JSON Lines
intake and saved candidate comparison. Expected under a minute
per phase, hard caps 180 s, 512 MiB, 16 MiB final and 4 MiB progress.
Preserve originals and close unused passes on failure. No retry
or changed alphabet. The mapping is an existing reversible convention
and cannot settle what the scribe wrote as a physical unit.
