# E651: lossless index of one external development text

Prospective after LR077 acquisition/LR078 version-metadata review. This is
source preparation, not another decoder or language test. Keep E650 unchanged.
Use exactly the frozen JK009278-ara1 bytes and header boundary. Assign the
ENTIRE work EXTERNAL_DEVELOPMENT before lexical inspection; no part is a new
validation/final work. Opening web excerpt and prior automated framing exposure
are retained. Any related cleaned/pre-clean/secondary version stays in the same
work group and cannot provide independent validation.

## Admission and fixed representation

Admit the byte source only for source-specific external development, with its
modern-edition, cleaning, placeholder-provenance, unmeasured-accuracy and unknown
item-rights limitations. This makes no medieval manuscript/physical-letter
claim. No publication/contact, legal certification or active dictionary change.
The original source, header, edition records and their checksums stay immutable.

Emit an ordered index of EVERY byte span, including the exact source header.
Offsets are absolute original-file UTF-8 byte offsets; concatenate span bytes
to reconstruct the source exactly. No NFC/NFKC, case/diacritic folding, spelling
repair, inferred missing text, silent skipped symbols or new witness merge.

Fixed provisional span policy:

- SOURCE_HEADER: bytes before the frozen body offset, including its end marker.
- STRUCTURAL_PAGE: literal `PageV[0-9]+P[0-9]+` at a non-word boundary.
- STRUCTURAL_MILESTONE: literal `ms[0-9]+` at a non-word boundary.
- STRUCTURAL_CONTINUATION: literal `~~`; preserve, do not infer word merging.
- WORD: starts with a Unicode Letter, continues through Letters/Marks. Preserve
  U+200C/U+200D only internally when followed by a Letter/Mark, and flag it.
  Preserve/flag tatweel and combining marks. No script/language filter.
- NUMBER: maximal Unicode Number run. ORPHAN_MARK: maximal unattached Mark run.
- OTHER: remaining maximal runs up to a typed span boundary. Retain punctuation,
  whitespace, controls, standalone joiners, heading markers and uncertainty.

For marker boundaries, adjacent Letter/Mark/Number/underscore prevents structural
recognition. Longer unrecognized marker-like strings remain explicit ordinary
spans, never silently discarded. The policy defines computational candidates,
not true historical words or pronunciation. Record Python/Unicode versions.

Derive an EXACT development word-type inventory (literal WORD strings, frequency,
first original byte offset and flags) and codepoint inventory. These are new
source indexes, not replacements for E063/E377 inventories or model alphabets.
No source-count comparison with native witnesses, language ranking or botanical
anchor search. Any later fitting resource needs a distinct registered experiment
with explicit view conversion, matched size/genre controls and omission checks.

## Qualification, checks and limits

Before source indexing, freeze code and scientific fixtures covering UTF-8 byte
offsets, header split, mixed scripts, composed/decomposed forms, internal and
standalone joiners, orphan marks, CRLF, final newline absence, valid/embedded/
near-miss markers, exact reconstruction and deliberately damaged indexes.
Qualify 1,000 seeded650+1 random mixed-script/markup strings (no native data).
Use deterministic seed651. An independent verifier imports no index producer:
check contiguous complete byte coverage, exact text, maximal typed-span rules,
marker boundaries and literal frequency/type/codepoint arithmetic. Freeze
qualification outputs before audit and full source outputs before final audit.

Only after qualification audit passes, index the one source. <=1200s/phase,
<=500MiB new artifacts, <=2,000,000 spans; stop/checkpoint at
cache/E651_STOP_AFTER_CURRENT_BLOCK. A partial index is CENSORED and supplies no
complete-source word statistics. Stream gzip JSONL; do not claim a partial
vocabulary is complete. Local CPU, no models/solver/GPU/Azure or downloads.

Report all counts as this exact development view, with plain-language question,
approach, findings, limitations and next step. Preserve failures/versions. No
native/protected/image exposure, fitting change, translation or decoder readiness.
