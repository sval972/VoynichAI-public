_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E878 — Retained runtime ledger diagnosis

19 October 2026 America/Chicago. Closed. PASS_SCOPED_PROVENANCE; RETAINED_LEDGER_DIAGNOSIS_AGREES.

## Plain-language explanation

**Question.** Why did E877's file check fail even though its small tokenizer and
serialization checks worked?

**Approach.** Two separate implementations classified every saved selected-file
row against the saved inventory and reference ledger. They did not re-import
the libraries or open, inspect or hash the referenced files. Counts keep repeated
module observations and distinct path strings separate.

**Finding.** Both analyses agree. Category row counts: {"ABSENT_FROZEN_INDEX": 52, "AGREES": 2198}.
There are 52failed rows representing 52
distinct failed path strings, among 2250rows/2200
distinct paths. Missing inventory prediction: True. Failure
component groups: [{"site_index": 2, "first_relative_component": "annotated_types", "category": "ABSENT_FROZEN_INDEX", "rows": 1}, {"site_index": 2, "first_relative_component": "pydantic", "category": "ABSENT_FROZEN_INDEX", "rows": 45}, {"site_index": 2, "first_relative_component": "pydantic_core", "category": "ABSENT_FROZEN_INDEX", "rows": 3}, {"site_index": 2, "first_relative_component": "typing_inspection", "category": "ABSENT_FROZEN_INDEX", "rows": 3}].
Denied-command/call-site provenance UNKNOWN prediction: True.

**Limitations.** A path missing from an inventory is not evidence of changed or
malicious bytes, a package owner, a runtime cause or a completed current hash
check. E877's reference skipped unadmitted file bodies; only admitted reported
files could be freshly hashed then. This new analysis remeasures no file
identity at all. Distinct path strings are not physically independent files.
Unrecorded process commands/call sites cannot be recovered from denial counts.
Shared JSON/OS/language ancestry limits the two implementations' independence;
manuscript reading follows. E877 remains NOT_READY.

**Next step.** Register a new bounded instrumented runtime observation to record denied-process request fields and call sites BEFORE denial and categorize only previously unadmitted loaded-path metadata. Keep all process denials and original E877 gates unchanged; no permission exception or actual child execution. Any payload admission or inventory expansion requires its own later frozen scope.

## Scientific correctness and preservation

Protocol experiments/E878_RETAINED_RUNTIME_LEDGER_DIAGNOSIS_PROTOCOL.md;
reg data/metadata/E878_preregistration.json; original final
results/E878/v1/independent_audit.json. Full failure rows/multiplicities retained
in original paired results, no truncation or discarded alternatives. All values
are descriptions of those retained ledgers, not a new payload measurement.
Fresh 30synthetic cases plus five staged failure paths;
analyzers tested with open/stat/resolve/readlink forbidden. Case coverage includes
known expected absence/identity/flags, aliases, malformed paths, preserved/absent
denial provenance, wrong paired result and bounded-summary refusal. Reused E865
reader5/process3/releasegate10 explicitly NOT fresh replay.
Freeze 126bindings/32selected runtime
fingerprints; original final 146bindings; driver 10.955218s.
One2722ASCIIderivedsummary COMPLETE/exclusive intent/strict paired return.
All owned children ended;14originalP0partials unchanged/178closed scopes.
No target import/referenced payload read, weights/model/source images/native
body/features/statistics/training/holdouts. Old E877 seal editions/addenda and
E875missingprobe/E870-E872-E855missingoriginals/E873unregistered draft/E867capstop/
E861differences/E847reserved-public flags remain. Raw witnesses/checksums/
uncertainty/split logs/LFS/Gitmap preserved. No push/publication/contact/cloud/reset.
No language, key, meaning, historical transmission or decipherment established.
