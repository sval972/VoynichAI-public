_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2017 — Can marked expansions obscure a known wrapping rule?

## Source and cohort

The only word source is the derived E013 aligned historical archive
data/processed/E013/v1/aligned_records.jsonl.gz, SHA256
3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d.
Use one new producer and one auditor pass. The source is the paired
Johansson, Menota, CC BY-SA 4.0. The literal history lookup returned
UNKNOWN_IN_INDEX_COVERAGE. Preserve documented E013 and E1981 exposures,
line and page events, alignments, rejected words and existing closures.
No raw edition, another record archive, Voynich material, image,
outside source or protected input.

Use original record order within original page events. Rebuild both
accepted spellings from identified marked spans and matching outside
chunks. Retain complete attached archival lines when all their original
records are accepted and at least four records are present. Preserve
unassigned, excluded and short line counts. Within each page concatenate
the selected record sequence for this synthetic exercise. Cut into
nonoverlapping 36-record chunks and preserve leftover dispositions.
This procedure makes controlled new line breaks. It does not assert
that selected words originally formed uninterrupted historical prose.

## Known-layout intervention and comparison

For each 36-word chunk fix capacity as the larger of its longest
abbreviated spelling and four times its mean abbreviated codepoint
length rounded up plus three. Lay out the abbreviated sequence
greedily at codepoint width one and interword gap one. Carry an entire
next word to a new line precisely when adding it would exceed the cap.
Retain the last line and every copied token. A supported chunk has at
least two lines. Validate all original line fit and strict overflow
inequalities against the exact inputs. Independently repeat the
construction on the expanded form with the same capacity rule and
its own source lengths as a positive construction check.

For inference, use the abbreviated layout and hold all its cuts and
word identities fixed. Replace only the marked paired spellings with
their archived expansions. The capacity and additive sign and gap
widths in this test may be reselected for each expanded chunk. Use
E2015's exact strict feasible or infeasible criterion. Under stability,
known wrapping remains admissible after expansion. Under sensitivity,
some changes produce a contradiction even while granting a free
additive width vector. Counting exact exclusions of the known
wrapping origin isolates the fallibility of the typed-width test
under this named intervention.

The primary event is expanded infeasibility on a supported chunk
with at least one marked changed word. Use at least 100 changed
chunks spanning at least 25 original historical page events. Include
zero events and keep identities from the entire fixed cohort.
Average within pages and then weight pages equally. Use 2,000 page
resamples and all single-page deletions, seed 2017000. Recurring
sensitivity requires the point and every deletion above .05 along
with the lower interval endpoint above zero. Otherwise preserve
exact examples below that margin as OPEN, mark zero only for no
observed exclusions, and classify low support as UNASSESSABLE.
This is one edition with related page events and synthetic cuts.

For an additional comparison, take the first two supported
chunks per page by original sequence, based on abbreviated
geometry only. They share an additive width vector by construction
before the intervention and may have different caps. Keep pairs
with no marked changes. Label each expanded pair as LOCAL_FAILURE
if either alone fails, SHARED_ONLY_FAILURE if both alone fit but
one width vector cannot fit both, or SHARED_SURVIVES. Check the same
shared premise as E2016 on just this fixed two-run pair. Report counts
and support descriptively. This does not reopen E2016 or estimate a
physical change in the source manuscript.

## Qualification and bounds

Check exact paired spellings and changes, both greedy and independent
prefix-index wrapping, final lines, designed sensitive and stable
examples, shared width proofs, and two complete owned flows. Preserve
the arithmetic certificates for expanded chunk and selected pair
decisions. For fits and counts store source identities, line spans,
geometry and proof data without original word strings. One exact
historical pass per phase, local CPU. Per-phase hard caps of 600
seconds, 512 MiB memory, 4 MiB decoded output and 4 MiB proofs,
with 1 MiB of flushed per-page checkpoints. Preserve original
failures and retire unused exact passes on failure. No native retry.
Use output-only verification and no reopening of earlier read scopes.
