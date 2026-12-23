# E955 — Paragraph flags are current-code marker-presence fields

21 October2026. CLOSED P0 PASS_SCOPED_PROVENANCE; P1 CURRENT_CODE_LINEAGE_ONLY.
Primary current-code readiness prediction: True.
Physical boundary readiness: False.
Historical executed-version equivalence remains UNVERIFIED.

## Plain-language explanation

**Question.** What do the paragraph labels in the original analysis path encode,
and do they establish physical or meaningful paragraphs?

**Approach.** Inspect six frozen current legacy code files, trace selected exact
source spans and test invented records in two separate programs. No manuscript
text/image, old result payload or specification page was opened; old build/run/
export scripts were never executed. Only stateless parser functions ran on owned
inputs. The reference has its own limited parser for this invented grammar.

**Findings.** The literal strings `<%>` and `<$>` set start/end booleans anywhere
in a reconstructed record. The parser removes these annotations from its text
view. The original analysis path selects TRAIN/eligible rows and divides them by
those booleans. The export names marker columns and explicitly documents marker
presence. A missing mark is not a verified paragraph interior; a present mark
does not by itself locate a physical boundary or establish its meaning.

Record reconstruction happens before flag detection. Repeated marks collapse to
presence, marks on one record do not propagate to the next, and their positions
are not validated as manuscript positions. The derived raw_source_lines field
uses LF joins, and raw_text strips record-edge whitespace. These derived strings
must not be called byte-identical originals. Build code checks original acquisition
bytes against saved hashes before decoding; original source bytes remain the
authority. The sidecar's positions are raw-field character offsets, not image
coordinates. The separate canvas inventory explicitly lacks a verified folio join.

**Limitations.** This establishes a bounded CURRENT-code path, not an empirical
replay of E002 or verification of the exact code executed then. Old result
provenance was not opened in this scope; historical execution equivalence stays
unverified. The human lineage interpretation is not independently certified by
matching literals. The manual reference covers only the declared artificial
grammar, not all IVTFF. Shared runtime/hash/JSON assumptions and Python I/O trace
limits remain. The code-only audit cannot establish independent physical/semantic
paragraph truth or its absence elsewhere. H006 remains untested physically.

**Next step.** Preserve marker-only descriptions and all old numerical results.
Before a new native H006 experiment, obtain an independently supported boundary
mapping with uncertainty, including illustration/spacing alternatives. A separate
history-reviewed paragraph-annotation contract lead may qualify a comparator;
line/transcription labels alone are insufficient. Existing IVTFF documentation
exposure/closed scopes must be reviewed before any proposed new reading. No new
native grid, threshold, image view or holdout opening follows here.

## Checks, process and honest scope

Actual two scientific actors and owned controller ended0; source/config/frozen
bindings and raw stdio verified. Same exact outer entry reads its freeze-created
immutable configuration; it does not recreate it. Checked OP007 manifest-plus-phase
launches bind stage/script/tag/hash and occupied slots. Python-open snapshots
show no denied actual scientific access. They are bounded observations before
output writing; permit-integrity reads occurred before those hooks and are not
included. No universal OS/library trace is claimed. Runtime libraries were existing
read-only resources; all new artifacts remained project-local.

Owned parser cases: 64; current ledger links:
22. The complete hand expectations and raw
ASCII fixture bytes were declared before legacy function execution. Controls cover
all marker positions, duplicates, absence, notes/drawings/uncertain forms, wrapping,
CRLF, noninheritance, invalid forms and typed field/hash/span scope refusals.
Four fresh driver outcomes test positive, explicitly incomplete, unassessed and
refused ledgers. Six real failed/missing/deadline actor controls cover both positions;
four exact outer outcomes/five failure-refusal controls preserve original slots.
Standalone success, four strictJSON refusals, and owned out-of-scope-open/Popen
Python-audit controls pass. Intentional qualification partials are synthetic;
they do not add original research P0partials or certify historical meanings.

## Preservation

255 closed scopes/19 original P0partials unchanged; E901/E933 separate nonpasses.
E952/E954 and all old missing originals remain absent. Preserve source bytes/
checksums/separate witnesses/uncertainty/frozen protocols-results/old negative
gates and source budgets. E329 fivefold, E741 gap support and old marker sensitivities
are not repaired or rerun.47TRAIN/28VAL/26FINAL, exposure exclusions, LFS and saved
commit mapping unchanged. No source query, native statistics/model/calibration/
training, role reassignment, GPU/install/cloud/push/publication/contact/reset.
Goal active towardabout1%remaining with checkpoint reserve. Structural fit is
not translation; no language, key, sound, meaning or decipherment established.

Protocol experiments/E955_PARAGRAPH_FLAG_LINEAGE_PROTOCOL.md.
Ledger data/metadata/E955_lineage_ledger.json.
Final results/E955/v1/independent_audit.json.
