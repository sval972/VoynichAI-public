# E991 — Fixed edit alignment versus explicit editorial span boundaries

22October2026 UTC. Register before implementation or new paired-cache decoding.

## Plain-language question

E989certified a large fixed core across all minimum-cost alignments of two
cleaned exports. That is conditional mathematical certainty, not editorial
truth. On the existing explicitly paired Wormianus abbreviation control, can
the same fixed edit score follow every documented span boundary? Can a match
shared by every optimum contradict a position the edition marks unchanged?
This calibrates the interpretation of a new method on real paired annotations;
it does not repeat E273's whole-word ambiguity test or establish physical glyphs.

## Existing evidence and exact inputs

Use ONLY E013's frozen aligned cache and redacted inventory, checked against
its original results/coverage/provenance, not raw XML reparsing or new extraction:

- data/processed/E013/v1/aligned_records.jsonl.gz,3648268bytes/SHA256
  3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d;
- results/E013/v1/alignment_inventory.jsonl.gz,8574947bytes/SHA256
  5561006c399ae50f22ab9ac56fb508d391195fb3c750c884ff74be405b0d3d69.

Expected63226original records:59158accepted/4068excluded; accepted37883unchanged,
21275marked_changed,0marked_unchanged;21615marked spans. Preserve every original
decision, source ordinal/path/byte anchors, page/line event identity, uncertainty,
case, combining/private-use characters, punctuation and whitespace. No new
tokenization, normalization, filtering, repaired annotation or smaller sample.
Source is the selected Old Norse scholarly edition0.9.9; resolved definitions
postdate the edition. Textual/editorial correspondence is NOT independent image
adjudication, physical glyph/word truth or multiple independent manuscripts.

E991_alignment_control_cache_history.json is UNKNOWN_IN_INDEX_COVERAGE. Manual
E013/E014/E265/E273review confirms extensive previous machine exposure, not first
use/pristine/independent corroboration. E273's38collisions/267single-map errors
and E265/E274negatives are already known and are not recomputed. Completed
report/protocol keyword review found no prior edit-versus-editorial-boundary
calibration; absence of a hit is not a novelty proof.

Private aligned cache stays ignored/local-only. Public inventory remains its
original tracked compressed metadata. Do not copy/recompress/rewrite sources,
alter E013results or promise local-cache availability in a clone. No request,
raw XML/entity/handbook/catalogue/image, native/holdout or source text human view.
E990's handbook/projectDesc reference is not a physical-source lead; that route
stays closed. E984/E989fixed metrics/results and E988original partial stay intact.

## Frozen estimand and partial editorial truth

For each accepted record reconstruct both complete readings by interleaving
its identical outside_chunks with ordered facs-am/dipl-ex text spans. Every
source scalar and every boundary must reconstruct exactly. Cross-check every
record against the original redacted public row, including form/chunk/span
SHA256and lengths, source metadata and all original fields. Keep excluded rows;
they do not enter alignment scores or become eligible by a new rule.

Global D is full unit-cost scalar Levenshtein: equal match0, substitution/
insertion/deletion1, no transposition, clipping or special whitespace. Same
literal model as E984/E989. Independently compute each global distance and each
paired marker-span distance. Let Dspan be the SUM of minimum edit distances
inside the individually paired am/ex spans; unchanged outside chunks cost0.
This is the minimum cost respecting ALL declared span-boundary vertices AND
the explicit outside-character matches. Adjacent empty outside chunks still
preserve separate span boundaries. It is stronger than only preserving outside
letters; report that distinction. Necessarily D<=Dspan. D<Dspan proves no global
optimum can respect the complete declared annotation frame, not that the edition
is wrong or that an abbreviation has been identified as a copying error.

PRIMARY: every marked_changed occurrence is compatible (D==Dspan).
ForecastFalse: a fixed unit score can trade edits across editorial boundaries;
actual prevalence is unknown. False iff at least one independently agreed
complete cost counterexample exists; True only if all21275changed records have
complete costs and none is incompatible; None if no counterexample is established
and some cost computation is censored. Always report full coverage/censor counts.
Required-reader disagreement/failure remains P0nonpass/partial, not a vote.
37883unchanged records are exact identity controls, not primary-score padding.

For each accepted reading obtain ALL-optimal universal exact match pairs with
the unchanged hash-qualified E988_universal_A.py/B.py cut algorithms (E989's
working mathematics). No representative traceback or preferred tie. A/B first
obtain D with independent row/anti-diagonal full-grid distance recurrences.
For every original outside-chunk scalar, source reconstruction supplies one
explicit paired scalar coordinate. A universal match from that original scalar
to a DIFFERENT expanded coordinate is a contradiction to this partial editorial
anchor. No universal match from that scalar is an abstention, not an error.
Matches originating inside am spans are UNSCORED, not correct or incorrect.
Do not infer per-character truth inside expanded spans or count all other
positions as ambiguous. Retain all coordinate facts without source characters.

If D==Dspan, a fully annotation-respecting optimal path exists, so universal
outside matches cannot contradict its anchors. Check this theorem as a hard
internal correctness condition. Contradictions when D<Dspan do not measure
physical reading error. Report unchanged/changed coverage separately, counts
of compatible/incompatible words, summed/max cost gaps, outside-anchor agreement/
contradiction/abstention, inside-span unscored matches and universal censoring.
No p-values/population inference, new decoder, native anchor or language claim.

## Bounds and independent execution

Each compressed input<=16MiB; complete decoded stream<=256MiB, each JSONLline
<=1MiB and LF-terminated, <=100000records. Strict UTF8/JSONduplicate/nonfinite/
surrogate refusal. A streams gzip; B independently uses bounded zlib gzip-member
decoding and byte-line scanning. Both check complete CRC/EOF/decompressed byte
hash/count. Concatenated valid gzip members and terminal zero padding are allowed
and retained in original raw hashes; other trailing/malformed/truncated data
refuses. Shared zlib/JSON/hash/runtime are disclosed, not independent sources.

Each full word/span distance DP<=1000000cells BEFORE allocation; larger is
COST_CENSORED, never no alignment. Universal certificate also<=1000000cells and
requires D<=4096, otherwise UNIVERSAL_CENSORED separately from cost assessment.
No widened caps, new weights, subsets or reinterpretation after source results.
All original rows processed and censored/failed/excluded records retained.

Two actors emit separate complete canonical ASCII JSONLnumeric/hash ledgers
in source order: record ordinal/IDhash, original decision and source-byte anchors,
reading hashes, costs/coverage, full outside/universal coordinate pairs and
contradiction triples. No source letters, words, chunks or marker texts in
tracked outputs/stdout. Compare COMPLETE ledger bytes plus SHA256/counts, then
aggregate results; no hash-only grouping, tie selection or partial-ledger pass.
Ledger<=96MiBeach; scope256MiBwith16MiBreserve. No source copies/decoded caches.

## Correctness and closure

Owned hand/exhaustive short-string controls compare both distances with a full
oracle, both universal sets with explicit all-path intersections, annotation
reconstruction/boundary positions and D<=Dspan/theorem. Include adjacent empty
chunks, multiple/unchanged spans, Unicode/combining/NUL/CRLF, a boundary-incompatible
example with a provably wrong universal outside pair, censor/None and mixed
counterexample-plus-censor logic. Test every record/public-hash/class/status/
duplicate-ID/schema/frame/GZIP/CRC/UTF8/JSON/line/cap failure; source decisions
are never silently changed. Fresh True/False/refusal/censored summaries and
immutable outer, both-position failure/missing/deadline/disagreement, complete
ledger missing/mutation/no-overwrite and plain-language report controls.
Reuse qualified active-tools/inert-archive release rules; invalid archived
failure data is preserved without execution. Qualify real owned4096ASCII display.

Local registration commit, checked OP007stages after manifest, correctness,
freeze/local release commit/terminal launch, sole actual control analysis,
one common<=4096ASCII aggregate view/exact original return, plain-language
report/exposure/state/session/seal/localcommit. No word/coordinate human listing.
Honest partial/truncation/no rerender/shortening/omitted peek or original rerun.
Expected sequentialCPU1–4minutes, actor240s/controller600s, estimated memory
<=1GiB(not measured). Notify before run; preserve per-record ledgers/terminal
receipts on interruption, end children and safely checkpoint before stopping.
No GPU/cloud, all artifacts/cache/TEMP projectlocal.

Preserve290closed/26originalpartials, E901/E933technical nonpasses, exact original
absences, raw/checksums/separate witnesses/uncertainty/frozen results/splits/
exposures/47TRAIN28VAL26FINALclosed holdouts/LFS/map and unrelated work. No
translation/language/key/cipher/meaning established. Goal ACTIVE/about1%remaining,
latest81%; finish reserve. No push/publication/contact/cloud/provision/reset.
