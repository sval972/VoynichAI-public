_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E842 — Encoding model explains all14pairs; original scientific gates unchanged

19October2026. Registration `ff112d39a`; qualified freeze/local commit
`8adaea8bc` preceded the complete14pair audit.

## Plain-language explanation

Some mathematical characters in the saved E841annotations were corrupted during
text input. E842 compared the original UTF8drafts with the saved records using
one declared explanation: UTF8bytes had been read by Python as cp1252text.
Both a codec-based implementation and a separate explicit byte-table reference
explain every annotation pair exactly.

The environment check identifies the precise boundary: PowerShell emitsUTF8;
Python's default piped input uses cp1252/surrogateescape unless UTF8mode is enabled.
The earlier attribution to PowerShell's file reading was too specific. The input
path as a whole was faulty. Actual tests on both Python runtimes reproduce the
legacy behavior and validate a direct-byte/strictUTF8decoder that rejects invalid
bytes and isolated surrogates.

We created14separate readable editions. The original images, observations, failed
decision, inputs, reports and finals remain unchanged. E841's original literal
gate stays partial. Recovering text encoding does not independently verify that
an annotation matches its source image, validate a probability calculation or
establish a manuscript reading. It makes a source-specific numerical audit
possible without another image view. That audit must still be registered first.

## Actual result and scope

P0 `PASS_SCOPED_PROVENANCE`,392checked bindings. P1
`EXACT_DECLARED_ENCODING_MODEL_ONLY`; P2
`ADDITIVE_READABLE_ANNOTATION_EDITION_ONLY`; P3
`ORIGINAL_SCIENTIFIC_GATES_UNCHANGED`. Producer/reference agree exactly on14pairs,
and the independent final reconstructs and verifies every separate edition.
Both original E839/E841scientific-final input bindings remain unchanged.

Seven pairs contain changed annotation strings: E839page6 and E841pages25–30.
Across them,25leaf strings differ from the intended UTF8version and22escaped
byte values are represented by surrogateescape characters in damaged evidence.
These are operational encoding counts, not original signs, letters, corpus
statistics or language evidence. Seven other pairs need no character changes;
their additive editions still retain the explicit derivation and provenance.

Each edition includes intended readable fields, original fields/automatic
metadata, raw draft/observation/intent hashes and derivationUTC. No original
observer confidence, uncertainty or source-image linkage is silently replaced.
Original data and readable fields remain separately identified. JSON escapes
preserve damaged surrogate evidence as well as valid intended Unicode.

E842reads only existing drafts/observations/intents and their audit metadata.
It reads no source PDF/page/image, native corpus, held-out text or source code
from the paper, and performs no numerical probability test. Public manuscript
examples/strings/model labels/global claims remain quarantined, with local
protected-group relationships UNKNOWN and no pristine/independence claim.

## Validation and limitations

Qualification passed276finite checks including all256byte mappings, Unicode/
nonBMP/literal-and-escaped JSON, ASCII/no-change cases, mismatches, wrong identity,
duplicates/nonfinite/invalidUTF8and surrogate rejection. Seven actual staged
and corrupted edition rejection. Six actual stdin process cases cover BASE/
BUNDLED legacy/fixed paths and invalid-byte/scalar rejection; three further real
success/failure/timeout controls end. All actual audit children ended, required
stages completed and guards were clean.305files and two executable fingerprints
were frozen; this is not a complete runtime or machine inventory.

The producer uses the declared codec; the reference uses an explicit256-entry
mapping with separate JSON/edition construction. They share Python/JSON semantics
and the same source files. Source-free tests and byte agreement are not external
scientific review. There remains one semantic observer. The exploratory diagnosis
and environment observations were known before registration and are disclosed.
No alternate encoding or normalization was selected after a mismatch.

Original draft timestamps are local observations, not independent proof of
original existence or semantic truth. The registration's E839timestamp fields
refer to original temporary draft mtimes; E841fields refer to the retained
copies. E841's earlier preservation manifest separately retains observed original
draft mtimes. Encoding equality proves the declared relation between retained
files, not their entire historical chain or the truth of the annotated formulas.

The current Python3.13logs retain SyntaxWarnings about byte-literal escape syntax
in negative fixtures; the fixtures ran and passed unchanged. No frozen cosmetic
repair or original scientific-gate promotion was made. All11historical actual
P0partials, source versions, separate witnesses, LFS policy and old-to-new commit
mapping remain unchanged. Structural fit is not translation.

## Artifacts and next step

Protocol: `experiments/E842_UTF8_ANNOTATION_ENCODING_PROTOCOL.md`.
Registration/freeze: `data/metadata/E842_preregistration.json` and
`data/metadata/E842_code_freeze.json`. Preserved E839drafts:
`data/metadata/E842_prior_E839_UTF8_drafts/`; preserved E841drafts retain their
original E841paths. Original records/decisions remain in their original scopes.
Independent final: `results/E842/v1/independent_audit.json`.
Readable editions: `results/E842/v1/editions/`, explicitly versioned and additive.
A future recorder adapter still needs qualification in its own frozen protocol;
do not claim every existing text-input route is now safe.

Next register a conditional audit of the paper's uniform eight-initial model:
independently calculate exact overlapping-run probabilities, compare its explicitly
approximate window expression, preserve26/47as separate parameter specifications,
and assess printed rounding without inventing a French frequency vector. This
would check a named calculation, not test native language or decipherment.
All work remains local; no publication/push/contact/cloud/reset.
