# E668: source-free raw-transcription origin/boundary ledger qualification

After closing E667oracle-coverage controls, prepare a NONDESTRUCTIVEsidecar for
the existing IVTFFcleaning. E661showed whole-locus exclusions can hide locally
plain recorded text; that does not certify physical glyphs, gaps or words.
No native corpus aggregation or changed tokenization in this qualification.

## Exact contract and provenance units

Input is a literal raw_text FIELD, not a complete physical IVTFFline/file.
Offsets count Unicode CODEPOINTSinside that preserved field, not UTF8bytes,
graphemes, glyphs or absolute source-file positions. Later source callers must
retain source SHA256/physical line pointers and original raw_source_lines.

Keep src/corpus/ivtff.py::text_view/split_segments unchanged and hash-bound.
The sidecar must reproduce exactly legacy text_without_comments, segments and
certain/uncertain boundary classifications, with identical accepted/rejected
syntax scope. NOUnicode normalization, spelling fold, gap join/split choice,
annotation repair, witness merge or new physical word assertion.

Partition every original raw field codepoint into nonoverlapping contiguous
pieces: emitted literal codepoint, removed layout whitespace, removed permitted
inline annotation, or inline DRAWINGseparator that emits the legacy synthetic
period. Preserve raw start/end/text, annotation value/type, output positions/
emission and every cleaned-character origin. Every raw codepoint retained once
in the partition, every cleaned codepoint traced to its exact raw origin.

Distinguish SOURCE_PERIOD/SOURCE_COMMAfrom DRAWING_SEPARATORand LOCUS_EDGE.
A legacycertain separator created by<->or<~>is not a literal source period.
Preserve brackets/braces and their internal punctuation; do not split inside
the legacy annotation nesting. Empty segments remain, never silently dropped.

For every source segment retain cleaned start/end, literal text, origins,
raw envelope if nonempty, exact raw interval BETWEENthe original neighboring
boundary pieces/locus edges, and:
- is_plain_EVA(exact original25lowercase character alphabet, nonempty);
- raw_literal_contiguous(no deleted character/annotation inside literal span);
- verbatim_between_boundaries(exact raw interval equals segment literal);
- left/right boundary-origin kind, explicit_source_period_bounded and
  source_period_or_edge_bounded flags.
These are descriptive provenance, NOTcorpus eligibility, word truth, semantic
role or a source lexicon mask. Annotation/whitespace adjacent to a literal can
make the between-boundary region nonverbatim. Old flags/strict_tokens remain
in the unchanged original parser/source artifacts.

## Tests, predictions and execution

16scientific fixtures: literal periods/uncertain commas, synthetic drawing
separators, internal/adjacent comments, position/paragraph tags, internal layout
whitespace, literal Unicode/codepoint offsets, bracket/curly punctuation, empty
segments/empty cleaned output, locus edges, malformed and unsupported tags,
and complete raw/output partition identities.

4096seed668generated raw candidates from bounded balanced literal/annotation
fragments and separators plus permitted tags/layout. Random insertion may make
a tag unsupported; preserve rejection, do not repair. Fixed generator before
outcomes, no native source strings/VAL/FINAL/images.
P1accept/reject parity with unchanged legacy text_view;
P2lossless raw partition and complete justified output origins;
P3exact legacy segment/boundary parity;
P4literal versus synthetic punctuation correctly distinguished.
No numerical acceptance-rate/word/language prediction.

Freeze code/fixtures before generation. Freeze outputs before independent audit
that imports NOnew sidecar producer: use legacy syntax oracle, literal raw-piece/
annotation interval checks, emission concatenation, origin positions and exact
segment reconstruction from old outputs. All4096cases/16fixtures represented,
failures/censors preserved. No hidden new corpus tokenization or output replacement.
Later ALL-TRAINinventory/eligibility requires separate registration after audit.

CPU<=600s/phase, <=128MiB, checkpoint cases at
cache/E668_STOP_AFTER_CURRENT_CASE. Expected seconds/minutes, no GPU/Azure/
download/publication/contact/reset/optical-gate extension. Physical Disk154/
NTFS140halts allresearch. Plain-language report and local commit.

