# E821 — Discarding sign class creates two vowel-place ambiguities

18 October 2026 local. Registration `f05b99580`; qualified freeze `d3d7e5faf` before actual source-record execution. CLOSED.

## Plain-language explanation

**Question.** Can we treat the documented vowel positions as one universal map, ignoring whether the main sign is flat or upright?

**Approach.** Turn E820's existing source records into two small maps. Test all twelve supplied class/place combinations, then ask the inverse question at every cell of a three-by-three qualitative grid. A separate program checks the results. No image or Voynich text is read.

**Findings.** With the sign class supplied, each map distinguishes all six labels, including no vowel. If class is omitted, lower-left can mean A or E, and upper-right can mean O or u. The inverse program correctly returns both candidates at those locations. The centre has no supported label. A decoder using this representation must preserve the ambiguity or obtain additional evidence about sign class.

**Limitations.** The grid is an explicitly declared coarsening of source relations. Head/above become TOP and foot/beneath become BOTTOM; these words are not asserted to be equal measured distances. This finding concerns a supplied symbolic representation of known development records. It is not a measured error rate, independent paleographic corroboration, a complete shorthand encoder or a Voynich reading.

**Next step.** Investigate the named omission rules in the source: the synoptic chart locates neglected vowels, neglected consonants and understood letters in chapters 5–7. Their actual rules remain unread. A separately registered bounded reading can determine what information is deliberately omitted and what, if any, reconstruction constraints are supplied. This is necessary before claiming a uniquely recoverable word representation.

## Exact finite results

Twelve forward cases and 27 inverse requests agree with the independently implemented reference: two known sign classes plus UNKNOWN, each tested at all nine qualitative grid locations. Each known class has six unique occupied cells and three unsupported cells. UNKNOWN has six unique cells, two ambiguous cells and one unsupported cell. Four of the twelve original class/place cases fall at an ambiguous class-erased location. These denominators describe this finite development model only.

|Class-erased location|Candidates retained|
|---|---|
|Lower-left|A, E|
|Upper-right|O, u|

All four fixed lost-candidate/false-unique output mutations were rejected. The no-vowel place is lower-right in both maps. Attachment versus detachment remains a separate source distinction; this model does not classify it. Uppercase V and lowercase u remain separately preserved in E820; model label `u` is the diagram-supported source label.

## Verification and provenance

103 source-free checks passed before freeze, including all finite cases, malformed inputs, uncertain/missing anchors, strict integer codes and output changes. Three real success/failure/timeout processes ended. Three actual subprocess fixture stages covered valid records, source refusal and altered-output rejection. Synthetic records were labelled and never reported as historical observations. No qualification failure occurred.

The producer parses bounded source position phrases. The reference independently matches the exact known descriptions and builds candidate sets; it imports no producer model. Actual execution and reference children ended under the 30-second limits, with clean terminal guards. The outer audit freshly checks the registered source-record bindings and execution receipts. The result is P0 scoped provenance PASS, P1 CONDITIONAL_PLACE_CONTROL_PASS, P2 KNOWN_SOURCE_QUALITATIVE_ONLY, P3 FULL_PHYSICAL_ENCODER_NOT_READY. Independent code does not establish historical intent or authenticate the single observer's transcription.

Only E820 page 14/15 observation records and its decision were semantically parsed. Zero new raw PDF/PNG reads, source views, rendering, acquisitions, OCR, network requests or native/protected/dictionary bodies. The E820 visual ledger remains one acquisition / 34 successful distinct / 36 attempted distinct / 37 events; PDFs 4 and 19 unread, 20 rendered/unviewed, 21–88 unrendered. No failed pixel test, uncertain table cell, stopped page or holdout was reopened.

All artifacts and process TEMP/cache remain local. Frozen inputs/results, separate witnesses, source checksums, uncertainty, LFS and commit mapping are preserved. A new seal helper appends index entries as bytes and asserts the old byte prefix is unchanged, avoiding the legacy helper's line-ending rewrites; the legacy helper and archived indices remain intact. No cloud, reset, push, publication or researcher contact. The allowance goal remains active toward 29% remaining.
