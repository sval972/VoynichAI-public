# E823 — One fixed ui value cannot satisfy the four recorded examples

18 October 2026 local. Registration `39742475a`; qualified freeze `2f6451bc9` before actual source-record execution. CLOSED.

## Plain-language explanation

**Question.** Can the historical rule be implemented by giving the spelling combination `ui` one fixed vowel value in every word?

**Approach.** Use only the four examples already read in E822. Preserve the exact word spellings and the source's stated dominant vowel. Construct a pair that requires different answers for the same input cluster, then check that certificate with a separate implementation.

**Finding.** The recorded text assigns u chief to `suite/fruite` and i chief to `Build/guile`. A function seeing only `ui` must return the same answer each time, so it cannot meet all four recorded requirements. Constant u and constant i each satisfy two examples; any other constant satisfies none. The certificate uses `suite` and `Build` as a concrete conflicting pair. Both contain the same cluster and demand different dominant-vowel outputs.

**Limitations.** This rejects one narrow simplification. The remaining letters, word identity or pronunciation could provide the missing context; a word-conditioned model or a relation retaining both u/i is not rejected. This does not prove a full shorthand word is ambiguous, that spelling cannot be recovered from all its signs, or that the Voynich manuscript uses this mechanism. The pronunciation labels are supplied historical premises from one observer's known-source transcription, not new predictions or independently verified modern phonetics. No physical vowel character or native key is identified.

**Next step.** Investigate the actual word-composition instructions and the graphical abbreviation of affixed particles. E822PDF26 refers directly to chapters10/11 and PDF28 begins chapter9. A separately history-gated, registered window can seek a complete one-syllable recipe, linked worked example, multi-syllable rule and composition constraint. Their exact PDF locations remain unknown. No source extension follows automatically from this certificate.

## Exact certificate and independent checks

|Exact source word|Literal cluster span, zero-based half-open|Source-stated chief vowel|
|---|---|---|
|suite|[1:3]|u|
|fruite|[2:4]|u|
|Build|[1:3]|i|
|guile|[1:3]|i|

The producer extracts words from the two exact HIGH premise literals. Its relation has one input key and two required outputs. The reference independently binds the premise strings and explicit word spans, groups required outputs by key, and verifies the conflict. A conflict for one input proves that the finite requirements cannot be represented by a deterministic cluster-only function. The result is not a global solver UNSAT statement, a key count or a search result.

Twenty-eight source-free checks passed, including exact spans, conflicting and artificially single-valued relations, uncertain/duplicate/missing/altered premises, case preservation and invalid case fields. Three real success/failure/timeout controls ended. Three actual subprocess fixture stages covered valid input, source refusal and altered-output rejection. Known premise strings copied into synthetic fixtures are disclosed; the actual historical record was not parsed during qualification. No qualification failure occurred.

Actual producer and separate reference subprocesses ended, required guards were clean, and the audit bound the actual bundle to the original E822 record and checked frozen inputs/receipts. Seven fixed mutations were rejected: removed case, changed vowel, changed word case, false functional claim, wrong conflicting pair, wrong score and a Boolean substituted for an integer proof index. Strict typed equality prevents a Boolean from passing as zero. Source semantics still depend on the original observer; independent code is not independent paleography.

P0 `PASS_SCOPED_PROVENANCE`; P1 `CONTEXT_FREE_UI_INCOMPATIBLE`; P2 `KNOWN_SOURCE_PREMISES_ONLY`; P3 `FULL_PHYSICAL_ENCODER_NOT_READY`. The two-of-four counts describe only these known development premises and are not estimates for unseen words. Copying supplied chief-vowel labels is not predictive success. Lowercase u/i are premise labels; page22's printed uppercase V is not silently normalized into a physical symbol here.

## Exposure and preservation

Only E822's COMPLETE PDF25 observation body was semantically parsed; its registered audit, seal and exposure metadata were bound. Zero new raw PDF/PNG bodies, views, renders, acquisitions, OCR, network, native/protected/dictionary bodies. Visual ledger remains E822: one acquisition /42 successful distinct /44 attempted distinct /45 events;98twice,4and19unread,20rendered/unviewed,29–88unrendered. Changed-particle rules and the missing `oo` table mapping remain unresolved; no stopped page or failed pixel scope was reopened.

All artifacts/TEMP/cache remain inside the project. Frozen protocols/results, raw checksums, witnesses, uncertainty, split/exposure logs, LFS and commit mapping are preserved. Useful work is committed locally; no push, publication, contact, reset redemption or cloud provisioning. The allowance goal remains active toward29% remaining; latest observed92% remaining.
