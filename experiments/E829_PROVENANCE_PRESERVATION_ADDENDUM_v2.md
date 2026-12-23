_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E829 v2 — Preserve actual registration-guard omission and failed final

19 October2026UTC. This additive record follows the failed actual final, before
implementation of a preservation-only checker. It cannot repair E829v1's status.

The registration script was invoked directly before local commitad6c33f17, rather
than through the required storage guard. The qualified frozen final requires
E829_registration_v1_guard.json. That file is absent; actual OP_E829_final_v1
returned1/FileNotFoundError after checking reading records, and wrote no original
independent_audit.json. Original code, freeze, results, views and failed logs stay
unchanged. Do not fabricate a guard, rerun registration, rerun the original final,
or weaken the original audit. E829 is an actual P0partial, bringing the preserved
historical total10→11; it differs from E828's correctly handled technical partial.

Implement a separately named preservation checker only. Before its actual audit,
qualify its failed-final receipt validator on fresh synthetic receipts: correct
failure accepted; success, live child, mismatched PID/time, dirty/incorrect guard,
and raw-size/hash changes refused. Do not call fixture guards actual orchestration.
No original source parse, render, decode, view, OCR or protected data. Freeze this
new code/qualification before its actual metadata-only receipt audit.

Actual audit must verify original prereg/freeze hashes,284 selected runtimefiles,
unchanged pre-view bindings, eight intent/observation identities and chronology,
no stop/pending intent, exact four field gate using the already-frozen reference,
and all actual later guard receipts. Confirm absent original registration guard,
failed final return1, childended, exact raw streams and missing original audit.
Hash all E829v1 artifacts plus failedfinal logs/guards and preserve their digests.
Emit preservation_audit_v2.json with PARTIAL_MISSING_ORIGINAL_REGISTRATION_GUARD
always; separately describe the checked documentary gate and complete view count.
No new P0PASS, no replacement original final, no verified decoder or uniqueness.

Record actual exposure1acq/58successfuldistinct/60attempteddistinct/64events:
37–44all COMPLETE once216;16thirdattempt (two216complete/one400resizedpartial),
31/98twice,4/19unread,20unviewed,45–88unrendered. E82831new400PNG remainsunviewed.
Add report plain-language provenance limitation, update state/registries/11actual
P0partials, scoped seal/local commit. No retry or new source inspection. Future
experiments must require registration/qualification guard existence and cleanliness
at freeze, before source access, so this omission is refused prospectively.
