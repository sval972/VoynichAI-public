# E669: all-TRAIN raw-origin sidecar and local evidence inventory

E668 qualifies the source-free sidecar. Apply it once to ALL ZL/IT processed
TRAIN records, without choosing words, folios or exceptions from the outcomes.
This is a new descriptive evidence view, not a replacement for E030 eligibility
or a declaration of physical glyphs, words, meaning or lexical membership.

Bind processed loci, split manifest, unchanged legacy parser, E030 records and
eligibility, E668 code/tests/audit and prior E661 context report. Select TRAIN
by record header before text features; verify group/page membership. No VAL,
FINAL, images, new source or old model rerun. Preserve each full processed row,
source hash, physical line pointers/raw_source_lines, raw_text and all flags.

Produce every record's E668 ledger, including empty/annotated segments and
uncertain/synthetic gaps. Check exact old cleaned/segment/boundary parity and
source identity. Raw offsets are Unicode codepoints inside raw_text only.

Prospective descriptors, all retained alongside old eligibility:
1. RAW_DOT_INTERIOR: plain nonempty EVA spelling, verbatim entire raw interval,
   both neighbors literal SOURCE_PERIOD. No global filtering.
2. CONSERVATIVE_P0P1_LOCAL: above, EVA alphabet, P0/P1 prose, not invalid,
   not linked_fragment, truncated or drawing_interruption. Those global issues
   can alter locus boundaries/context, so conservatively block the whole line.
   An alternative/ligature elsewhere need not erase a locally literal interval;
   keep that global flag and original strict exclusion explicitly.
3. CONSERVATIVE_P0P1_EDGE_SENSITIVITY: same but permits LOCUS_EDGE neighbors.
   Keep separate, do not silently count as interior or prefer after outcomes.
4. OLD_STRICT_INTERIOR: original E030 strict-eligible locus, original segment
   index interior (0<index<len-1). Retain its entire original token sequence.

Inventory segment counts/unique literal types/loci/groups by witness and each
descriptor; intersection with old strict interior, including old-only cases
with removed annotation/layout. Also count source boundary kinds, original
flags/exclusions and all locus types. Counts are descriptive, not independent
samples or a translation success rate. No post-outcome change of mask.
Do NOT privilege E661 repeated targets, fit dictionaries, rerun length/power
exclusions or use local source evidence as trusted dictionary membership.

P1 exact legacy parser parity and complete all-TRAIN source/segment coverage.
P2 every local descriptor has a literal provenance certificate.
P3 old whole-locus strict flags and E030 memberships remain unchanged.
No predicted coverage increase or numeric language result: new view can both
add segments from rejected lines and withhold formerly cleaned intervals.

Freeze implementation and 12 selector fixtures before native processing.
Output freeze precedes independent audit importing no selector/sidecar producer;
replay E668 literal checker, old parser, all selection and old memberships,
source equality/order, denominator summaries and split/exposure log.

CPU expected 1–3 minutes/stage, max600s/stage and 1GiB outputs. Stream gzip
checkpoints per locus; cache/E669_STOP_AFTER_CURRENT_LOCUS preserves prefix
as CENSORED, no complete aggregate claim. Physical Disk154/NTFS140 halts all
research. No GPU/Azure/downloads/contact/publication/reset. Report must explain
findings simply; freeze/audit/seal/local commit before another experiment.
