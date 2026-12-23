_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E662: fresh medical composite-sign DEVELOPMENT controls

After E659–661, prepare a fresh known-source control family matching the
native-sign->plaintext-chunk direction. This is artificial compression, not an
asserted historical shorthand/Voynich mechanism. No native data/key search.
The earlier plainletter->cipher-component E644/E648family is different;
no failed-gate rescue or silent replacement of old controls.

## Exact source windows, roles and dictionaries

Reuse ONLYunchanged E653all_word_projection_ledger, original E651lossless spans,
raw LR077source and whole-work DEVELOPMENTrole. Take accepted word indices
0..19999as ENGINEERING_DESIGN,20000..39999as DEVELOPMENT_PROBES. These are
already-exposed sequential portions of ONEwork, not external validation/test
or independent sections. First16distinct literal design words in source order
become labeled anchor pairs. No frequency/length/coverage-based anchor selection.
Retain all40000words/source offsets/span indices, repeated occurrences and
literal spellings. No source correction, Unicode/word-boundary repair or source
sampling elsewhere. Later words must not affect codebook/chunk selection.
Related versions remain one source group. No Arabic authenticity/meaning claim.

## Three teacher codebooks, selected ONLYfrom design

C1: one distinct native unit for every distinct design Unicode character, each
mapped to that one character.
C2: same single-character values plus the8most frequent WITHIN-WORDbigram
strings in design, descending overlapping occurrence count, literal Unicode
tie-break. C4: same singles plus top8each of lengths2,3,4using identical counts.
If fewer8available for a length, keep all without choosing alternatives.
Allvalues unique by literal string; inventory max64, else NOTREADY(no truncation).
Opaque nonnegative integer unit IDs are assigned by fixed seed6620/6621/6622
permutations of the complete pre-permutation sorted value list; IDs do not reveal
which values are longer. Record all selection counts/permutation recipes in
TRUTH_ONLY. C1/C2/C4bounds1/2/4respectively.

Encode source word with deterministic longest available matching codeword at
each source offset. This teacher encoder is canonical; teacher DECODING is
literal concatenation of codeword values. A probe word containing characters
outside design inventory is TEACHER_UNDEFINED, retained without ciphertext/
inputs omit teacher maps and probe plaintext, but this is not double-blind.

For C2/C4, each composite value has an explicit NON-UDalias certificate:
one composite-sign sequence and its all-single-sign sequence yield identical
plaintext. Reading either sign sequence by the fixed map is nevertheless
unambiguous. UDhere concerns recovering original sign segmentation from the
plaintext value stream, not whether a supplied native-unit sequence can be
read forward. No claim that non-UDmeans an unreadable script.
C1distinct fixed one-character codes supply a UDcontrol by construction.
Preserve canonical and all-single encodings for each known probe when different,
rather than calling a surface alias a different meaning.

## Artifacts and prospective use

Save teacher maps/recipes/alias certificates in TRUTH_ONLY, labeled anchor pairs
separately, and probe native-unit sequences without plaintext/teacher values in
WORKER_INPUT. Source answer records live separately, retaining original offsets,
design/probe type overlap roles(ANCHOR_TYPE,DESIGN_OTHER_TYPE,NEW_AFTER_DESIGN).
All raw sources/exposure/indexes unchanged. No recovery is run in E662.
A later separate registration fixes known-word clue arms and recovery/prediction
caps after construction/audit. Do not count teacher/oracle maps as recovered keys.

Report codebook/unit counts, all-defined/undefined types/tokens, compression,
design-anchor unit coverage and repeated/novel source types; no native match,
language ranking, historical claim or benchmark independence. Type and token
denominators explicit; selected windows are fixed, no favorable resampling.

## Correctness, preservation and resources

Freeze generation code/tests before source control construction. Scientific
fixtures: within-word overlap counts, tie handling, literal Unicode, longest
match, repeated units, seed-label invariance, source-outside-alphabet retention,
first-distinct anchors, non-UDalias despite deterministic forward reading,
and token/type role partition. Qualify every binary word length1..8(510)
under every16subset of length2composites:8160canonical roundtrips against an
independent longest-prefix matcher, plus all alias certificates.
Independently replay EVERYsource selection, chunk count/ranking/permutation,
canonical/single encoding, undefined record, source role/offset, alias and
summary WITHOUTproducer imports. Freeze outputs before audit.

CPU<=600s/phase, <=256MiB; expected seconds/minutes, no GPU/Azure/download.
Checkpoint after source block at cache/E662_STOP_AFTER_CURRENT_BLOCK. Physical
Disk154/NTFS140halts allresearch. Preserve failures/censors, plain-language report,
local commit/state. No native/protected text/image, publishing/contact/reset or
closed gate extension. Continue user allowance target afterward.

