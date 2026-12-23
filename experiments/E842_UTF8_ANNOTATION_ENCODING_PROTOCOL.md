_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E842 — Additive annotation-encoding audit and strict UTF8 input qualification

Register before implementation/comparing complete annotation sets,19October2026.
No source PDF, page image, text extraction, native corpus, holdout, mathematical
evaluation, network or original experiment rerun. This is an encoding/provenance
experiment on existing annotation files, not a decipherment or gate repair.

## Plain-language question and known diagnosis

E841's literal checker rejected mathematical strings. The original recorded
observations and failed decision are preserved; its original final passed with
P1partial and remains unchanged. Six original UTF8drafts are separately retained.
E839used the same annotation path; its eight original drafts remain project-local.
Can one specific encoding model explain the saved annotation fields exactly,
without looking again at any source page? Can a strict byte-input route prevent
the problem in future annotations?

Read-only environment diagnostics already show PowerShell7.6.5emitsUTF8, while
both Python runtimes default piped stdin to cp1252 with surrogateescape unless
`-X utf8` is supplied. This corrects the earlier overly specific attribution to
PowerShell's file reader. The two mismatching E841field comparisons are already
known exploratory diagnostics; the complete14pair audit is not yet run. Do not
claim a blind discovery or independent semantic truth.

## Frozen model and predictions

Retain E839drafts byte-for-byte before analysis, including hash/observed timestamp
metadata. Timestamps do not independently prove when a draft existed. Bind14pairs:
E839pages1–8 and E841pages25–30, each draft/original observation/intent bySHA256.
Original source-image hashes, page/path/dimensions/UTC/flags stay unchanged.

Single model: the original UTF8draft bytes were decoded using Python cp1252 with
surrogateescape before JSON annotation parsing. JSON whitespace framing outside
values is immaterial. Model expected annotation fields must equal the corresponding
original observation fields exactly; require matching page and intent linkage.
No alternative codecs, normalization, character guessing, field dropping or
source re-view if a pair fails. Unknown pair =>no corrected edition for that pair.

Producer uses the declared standard codec plus independent strict JSON handling.
Reference implements a separate explicit256byte mapping, using U+DCxx for bytes
undefined by cp1252, and separate duplicate/nonfinite checks. Allow escaped
surrogates only in damaged evidence, flag/count them; strict intended UTF8drafts
must contain only Unicode scalar values. Preserve raw bytes/hashes/error records.
Share Python JSON/specification limitations explicitly.

For each exactly explained pair, create an additive annotation-v2 artifact with
intended UTF8fields and original automatic source/intent metadata, original/draft
hashes, derivationUTC/model and explicit no-new-view/no-gate-repair labels. Preserve
the original fields separately; do not replace any original observation, decision,
report, final, protocol or partial status. Encoding equality is not independent
confirmation that an annotated formula matches the source page. One semantic
observer remains; public native examples/strings/global claims stay quarantined.

P1 EXACT_DECLARED_ENCODING_MODEL_ONLY if all14pairs agree producer/reference;
otherwise PARTIAL_OR_UNKNOWN with exact pair outcomes retained. P2
ADDITIVE_READABLE_ANNOTATION_EDITION_ONLY for eligible pairs. P3
ORIGINAL_SCIENTIFIC_GATES_UNCHANGED always. Predict all14fields will be explained;
report failures without changing the model. This does not promote E839/E841gates
or establish a probability result, model, language, key or meaning.

## Source-free qualification and future safe path

Test all256mappingbytes against a separate codec oracle; Unicode/nonBMP/maths,
literal and escaped JSONUnicode, duplicates/nonfinite/invalidUTF8/surrogate input,
ASCIIunchanged, mismatch and wrong-identity fixtures. Exercise actual producer,
reference, edition-builder and final with positive/mismatch/missing/failed-stage
fixtures; synthetic guards/process receipts labeled. Real process success/failure/
timeout controls end. Bind exact clean registration/qualification scripts/guards/
logs/chronology atfreeze/commit before actual14pair audit.

Qualify actual BASE and BUNDLED child stdin paths using synthetic UTF8JSONbytes:
legacy text-reading mode without-X must reproduce its recorded cp1252/surrogateescape
model; fixed mode uses `-X utf8` and direct byte-read/strictUTF8decode/JSONscalar
validation, preserving exact values. No PowerShell content pipe or implicit text
decoder in the qualified future path. Invalid bytes/scalars are rejected, never
replaced. All outputsASCIIescaped for transport. These fixtures contain no native
text or source-paper excerpts. Do not run any original recorder on source data.

Actual local audit expectedCPU<1min/elapsed<2min/newstorage<3MiB, noGPU/environment/
Disk154/NTFS140stop/no nextstage; no hardOS/service guarantee. Failed required
checker =>originalP0PARTIAL/no backfill or final rerun. Scope closes after one
audit; keep negative results. Plain-language report/state/scopedseal/localcommit,
including a precise cause correction and original-gate preservation. No publication,
push/contact/provisioning/reset. GoalACTIVEtarget29%,latest73%remaining.
