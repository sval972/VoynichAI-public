# E673: lossless authentic cipher/answer format index, no decoder yet

LR080acquires Copiale transcription and German answer as whole-work exposed
DEVELOPMENT. Preserve both exact files and separate roles. Neither is a clean
line-aligned teacher by assumption. Do not transfer mechanisms to Voynich.

Index every physical LF-delimited line with exact raw UTF8text/byte interval,
newline kind and physical line number. Preserve all bytes, indentation, case,
uncertainty, comments, catchwords and special answer notation. Partition each
full raw line into maximal whitespace/nonwhitespace pieces, no normalization.
Coordinates are raw UTF8byte intervals plus field-local codepoint bounds;
these are transcription-code fields, not established physical manuscript units.

Classification uses a view after leading ASCII spaces/tabs only, leaving raw
text unchanged. Exact anchored ## +horizontal spaces+ PAGE +horizontal spaces+
ASCII digits +optional horizontal spaces => PAGE_HEADER; other ## => COMMENT;
other leading # => CATCHWORD; empty after layout => BLANK; otherwise BODY.
Header IDs retained literally with numeric metadata, never reordered/repaired.
Page-like comments not matching grammar are flagged. Body before any header,
duplicates/nonmonotonic IDs, missing counterpart pages retained, no silent skip.

For BODY, candidate fields are maximal nonwhitespace runs after leading layout.
For CATCHWORD, runs after the single source # marker, retaining prefix offset
even when # is attached to its first field. COMMENT/PAGE_HEADER/BLANK have no
body fields. All full-line pieces remain separately reconstructible.
Cipher fields named CIPHER_CODE_CANDIDATE; German fields ANSWER_FIELD_CANDIDATE.
No field assumed plaintext word, physical glyph or fixed one-letter output.
Flag literal question mark, brace, asterisk and uppercase character presence;
do not decode, fold, strip marks or infer legend meanings. Catchwords retain
their own role and never silently enter/disappear from body counts.

Record maximal adjacent BODY physical-line runs between blank/comment/page/
catchword events, preserving every line/field reference. These are generic
BLANK_DELIMITED_BODY_RUN candidates: source notes motivate them for cipher
document-line framing, not a guarantee of matching German lines or paragraphs.
No joining German line-broken words or recovering unknown capitals/logograms.

Summaries per source role: line kinds, raw pieces/fields/flags, page header list,
body/catchword membership and unparsed/preheader/duplicate/order issues. Paired
inventory by EXACTunique page ID only; keep missing/duplicate IDs explicit,
compare counts without creating word/line alignment. No word/language score.
Readiness for a later page-scoped correspondence check requires no unassigned
body, no duplicate page IDs, and equal page-ID sets. This does NOT qualify
exact decoder scoring, complete plaintext or independent hidden evaluation.

16fixtures +4096seed673source-free documents, both source roles, including
Unicode byte/codepoint offsets, CRLF/unfinished files, indentation, wrapped
body runs, catchword attachment, empty marker, page changes/preheader/duplicate/
unknown syntax, braces/question/asterisks/capitals and protected-role rejection.
Freeze code before qualification; output freeze/independent literal audit
before source transfer. Source outputs freeze before complete independent
source-byte/piece/field/line-kind/run/page/summary audit. Independent checker
imports no producer, uses direct byte slices and manual character scanning.

P1 every byte reconstructs, fields trace to exact unchanged raw intervals.
P2 format events and uncertainty never silently discarded/reclassified as words.
P3 source/header/run membership and page-pair denominators audit exactly.
No predicted page/body count or readiness success. Source notes/answers already
exposed; not a new blind claim or novel historical decipherment.

CPU expected under2minutes/stage,600s/256MiB; checkpoint source per line and
qualification per document. cache/E673_STOP_AFTER_CURRENT_RECORD preserves
CENSORED prefix, no full claim. Physical Disk154/NTFS140 stops all work.
No new source/image/protected features, GPU/Azure/download/install/contact/
publication/reset or model execution. Plain report, seal/localcommit. Include
LR080raw-source Git retention addendum without rewriting old seal.
