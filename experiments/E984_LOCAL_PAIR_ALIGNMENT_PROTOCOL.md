# E984 — Ambiguity of a fixed literal alignment between two historical exports

22October2026 UTC /21October America/Chicago. Register before analysis code.

## Plain-language question

Can the already cached Casebook diplomatic/normalized exports be aligned uniquely
under one fixed literal character-edit model? Their labels alone do not supply
known abbreviation expansions. Multiple equally good alignments would prevent
choosing correspondences from this score alone. A unique optimum would still not
prove original writing, abbreviation, semantic identity or a historical encoder.

## Exact existing inputs and prior exposure

Reuse ONLY the two entries in data/metadata/comparison_selected_manifest.json
from foreign repository commit decc4caaa6515b86e42a219d1da8d81114736f2e:

- Casebook_diplomatic:14937bytes, SHA256
  5ccd73ac3336273cfcc1696038a34e02420c170075064745b83e1ecb9b7eb836;
  Gitblob71eff6a155162d49ab0c0dd2260127de721b707b.
- Casebook_norm:15227bytes, SHA256
  818f399773c29b13f5f05ac816c51fb9599a3011afd24ad358594dda17ad0961;
  Gitblobffcd583be3c71269aa71db4fde7f2036bba71825.

Paths/URLs in the selected manifest govern. Source history lookups for both
literal URLs/SHA256 are UNKNOWN_IN_INDEX_COVERAGE, not first-use evidence.
E004a already decoded these complete files and reproduced published character
statistics; E004b used correlated historical representations and documented
boundary, chronology and cleaning limits. These are reused DEVELOPMENT inputs,
not independent sources or fresh confirmation. No Casebook text has yet been
read/analyzed in this new scope; preparatory availability metadata and raw-byte
hash verification are disclosed separately. No other corpus, code, source,
new download, historical metric table, source version or native data input.

Original selected manifest states no repository licence inferred; raw third-party
text/code remain in their ignored local research cache. Never force-add, copy raw
text into tracked results, alter ignore/LFS rules or promise clone availability.
Track pins/derived nontext summaries only. Preserve raw cache byte-unchanged;
local reproduction requires the preexisting cache. No rights certification.
E038's different Hebrew physical-terminal-form gates remain unchanged; this is
not a replacement physical control or a causal abbreviation comparison.

## Fixed estimand, prediction and computation bounds

Independently verify cached size/SHA256/Gitblob, then strict UTF8. Preserve EVERY
decoded Unicode scalar, including case, punctuation, combining characters,
spaces and original terminal CR/LF. No stripping, casefolding, normalization,
retokenization, merging, uncertain-character repair or physical glyph claim.
Expected raw size pins govern; per input<=65536bytes/32768scalars. No human text
display, vocabulary, linguistic feature, entropy, language score or native
comparison. Literal scalar alignment is only a representation diagnostic.

Order diplomatic=>normalized. Global Levenshtein model: equal-scalar match cost0;
substitution, deletion and insertion each cost1; no transposition/free gap,
prefix/suffix clipping or special whitespace. Count distinct optimal transition
paths through the full position grid, SATURATING at2 (1=unique,2=at least2).
Different edit paths are not automatically different linguistic interpretations.
Do not trim equal prefixes/suffixes, which could hide optimal-path ambiguity.

PRIMARY True iff a complete independently agreed computation has exactly one
optimal path. False iff it has at least2. Forecast before analysis: False.
Report exact distance and saturated path count, not the number of all paths.
No representative matching or transcription change follows from either outcome.

A computes an exact bitset LCS length, giving valid insertion/deletion upper
bound U_A=n+m-2LCS, then row-oriented banded distance/path-count DP. B obtains
a valid explicit edit upper-bound witness from installed difflib.SequenceMatcher
(autojunk=False; heuristic witness only, never the distance answer), validates
its source coverage/equality/opcode costs, and independently computes distance/
path count in anti-diagonal order. Shared unit-cost recurrence/UTF8/hash/OS/runtime
are disclosed. Different valid upper bounds are internal diagnostics, not tuned
criteria. For any valid U, all optimal paths of cost<=U lie within|i-j|<=U;
nonnegative costs permit pruning prefix costs>U. Thus a completed banded result
is exact under this declared model, not a heuristic distance.

Each bound must be<=4096 before its DP; larger bound=>COMPUTATION_CENSORED/None,
not no alignment, uniqueness or family rejection. No widened band, new cost,
score, trim, client or variant after actual result. Preserve each actor's own
bound/algorithm/witness diagnostics; scientific projection compares only fixed
source frame, exact distance, saturated count and primary verdict. Disagreement
or required process failure is a nonpass/partial, never a majority vote.

LocalCPU expected1–3minutes actual run; actor<=180s/controller<=450s,
scope64MiB, row/diagonal state only (no full quadratic matrix dump). Record and
preserve terminal timeouts/partial outputs. Finish/checkpoint before stopping.
No GPU/cloud/provision. All artifacts/cache/TEMP remain projectlocal.

## Correctness, closure and reading

Before actual source analysis, compare both algorithms against a full unbanded
distance/path-count oracle on exhaustive short owned strings and hand-worked
empty/equal/substitution/insertion/deletion/repetition/ambiguous/Unicode cases.
Test saturated counts, bounds, all optimal paths versus unsafe prefix/suffix
trim, deterministic upper-bound witness replay, zero/narrow/exact bands and
censoring. Verify input hashes/terminal CRLF and scalar counts on owned frame
fixtures. Test fresh positive(unique), negative(ambiguous), refusal/censored and
both-position failure/missing/deadline controller/immutable-outer paths.

Freeze report/summary generation for True/False/None, so a source or computation
nonpass never assumes a result/document exists. No human documentary-note stage
is required for this numerical local test. Preserve E983originals and apply
OP008's lesson about testing closure branches; its documentary descriptor policy
does not itself validate this different numerical experiment.

Qualify one real owned4096ASCII presentation and retain/verify its exact tool
return. Actual one common summary<=4096ASCII contains aggregate diagnostics/
checksums only, no raw text, alignment characters or member/source snippets.
Retain complete/partial/truncated original return without reprinting to repair.
No original E981view, E983source route or old tail is reopened.

Local preregistration commit, checked OP007 stages after manifest, owned tests,
freeze/local release commit/terminal launch/sole actual local computation,
small original reading, closure/report/state/session/seal/localcommit. Explicit
local-input bindings remain separate from tracked release bindings to preserve
ignored-source limits. Every report has plain-language question/approach/
findings/limitations/nextstep. Preserve raw/checksums/separate witnesses,
uncertainty, frozen failures, all25originalpartials/absences, E901/E933 separate
technical nonpasses, E981coverageFalse/E982opaque-only success/E983partial,
native47TRAIN28VAL26FINAL and all split/exposure/exclusion/closed-holdout logs,
LFS filters and saved local commit map. No decipherment/language/key/cipherfamily
claim. No push/publication/contact/provision/reset. Goal ACTIVE/about1%remaining.
