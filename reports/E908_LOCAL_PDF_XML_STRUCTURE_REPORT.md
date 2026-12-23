# E908 — Independent parsers agree, but the page inventories do not

20October2026. CLOSED. P0PASS_SCOPED_PROVENANCE;
P1PARTIAL_OR_UNSUPPORTED_METADATA; predictionFalse. All actual stages complete.

## Plain-language explanation

**Question.** Do the PDF and scan inventory give a coherent page count before
we use them to plan a physical review of this book?

**Approach.** Two different PDF tools checked every page's count and geometry.
Two separate XML interpretations checked every source-order scan leaf's number,
type and page-number metadata. We froze the rules and count predictions before
parsing. No page text or image was extracted or viewed.

**Finding.** The PDF has1,092pages, the XML has1,098leaf records, and the earlier
catalogue asserted1,096images. Both PDF tools agree, and the two XML projections
agree exactly, so this is a reproducible source-inventory discrepancy under
these tools rather than a disagreement between the selected parsers. Both
count predictions failed; both independent interpretation predictions passed.
The inventory coherence gate fails. No PDF/XML alignment is admitted.

**Why it matters.** A catalogue image count cannot safely serve as a physical
page count or offset. Using it to pair figures and printed names could create
wrong labels and misleading model results. This experiment catches that risk
before any pictures become control examples. It has not identified a Voynich
plant or translated a word.

**Limitations.** The XML includes deletion and scan-card categories, which may
explain export differences, but that is an untested hypothesis. We did not
inspect export flags, filter the inventory, delete records or infer a global
offset. Matching a filtered total would still need physical correspondence
evidence. The XML Title marker is atindex7; it is not established as PDFpage8
or any other physical page. Both files are from the same digitization, not
independent botanical witnesses. Edition, volume/date, image fidelity, label/
modern-taxon truth, rights, copying and pretraining overlap remain unverified.

**Next step.** Keep the failed inventory gate and all three counts unchanged.
A separately registered PDF-only physical review can use its independently
verified page geometry and the already proposed fixed PDF1–8window to inspect
visible publication details. It must not use XML indices to assign PDF pages
or claim aligned-control readiness. This is a different question, not a repaired
E908pass. Alternatively, a new explicitly registered export-field hypothesis
could test the discrepancy; no field's existence or meaning is established by
our metadata projection. No automatic filtering, alternate copy or adaptive
window extension. Figure/name controls and any new rejector still need their
own grounded evidence and frozen fitting/evaluation roles before scores.

## Frozen counts and complete independent metadata

| Registered prediction | Observation | Result |
|---|---|---|
| PDFcount1096 | pypdf/Poppler1092 | False |
| XMLrecords1096 | ET/minidom1098 | False |
| All-page PDF geometry agreement within0.0051points | Agree for all1092pages | True |
| Full selected XML projections agree | Exact agreement for all1098records | True |

PDF/XML count equality isFalse, so P1 retains the inherited unsupported-metadata
label. Its wordPARTIAL does not mean a missing original stage: P0PASS and all
required actual processes/receipts completed. No seventeenth originalP0partial.
Allpage PDF geometry arrays and all source-order XML leaf projections retained
machine-side without selection. PDF count/geometry from pypdf6.10.0 strictTrue
versus Poppler pdfinfo; ET/minidom share Expat, limiting independence.

Every PDF MediaBox is[0,0,385.74,551.52]points; CropBox separately
[0,0,385.7,551.5]. First8pages rotation0/UserUnit1; all page metadata is retained
and independently checked. No exact raster dimensions, crop decision or global
alignment inferred from rounded Poppler tokens. No PDFtext or pixels inspected.

All XML leafNum values are unique integers0..1097 in source order. Type counts:
Normal1087, Delete2, Cover2, Title1, Copyright1, Contents1, ColorCard2,
WhiteCard2 (literal source keys Color Card/White Card retained). No missing,
multiple or nested pageType case in this source projection. First8records lack
pageNumber occurrences; no whole-book printed-number claim follows. Literal
Title marker XMLindex7 retained as a tentative metadata locator only. Other
raw XML fields were not projected as export explanations. Parsed XML values
obey entity/EOL normalization; original raw bytes/checksums remain authoritative.

## Correctness, freezing and operations

59owned source-free checks, three actual20/21/22page synthetic
pypdf/Poppler/ET/minidom pipelines, malformed-source refusal, deliberate
geometry-corruption refusal, four injected driver cases, three additional
same-command failed/missing/deadline cases, five strict-byte reading-recorder
cases and three actual owned success/failure/deadline controls passed before
source access. Inherited qualification subtree namev2 is only a new-scope path,
not a new E908qualification failure. OriginalE851failure versions remain intact.
All source-free fixtures synthetic, external requests0, actualbookparses0 there.

Exact E851scientific method code reused through hash-bound new-scope adapters;
prospective changes512→2048pagecap/1MiBXML/200000nodes/expected1096 were fixed
because of the prior source imagecount before actual parses. No source-driven
parser/tolerance/field/count/offset repair. New scoped IO uses exact E907paths;
raw payload bindings remain in registration/final but separate from release
staging, no forced add or duplicate payload. Freeze binds281
project paths and64selected runtime files, complete selected
pypdfPython code and selected Poppler/XML/Python executables/modules. Fingerprints
match the previous selected profile, not full OS/native-library/trust inventory.

Registration586f7a1c3, qualified release399cd4599, completed permit before actual
local run. Pipeline~5seconds, independent final~19seconds; terminal guards0/no
storage events/no stop; all owned local children ended.30sworker/180spipeline
ceilings, localCPU/noGPU/network. Final independently verifies exactcommands,
rawoutputs/receipts/timestamps/sourcehashes/fullmetadata before the single
bounded authored inventory projection. One original COMPLETE read, no rawbody/
parserstdout/text/pixels view or shortened rerender. Original final unchanged.

Post-final reading-receipt invocation initially failed because the storage
guard does not forward arbitrary recorder arguments. Original failed guard/
traceback retained; no return was written by that call. A new operational
wrapper supplied the fixed arguments to the unchanged frozen qualified recorder
and completed the original intent under a new guard. No source parse or human
view repeated, no change to originalP0/result, no additional originalP0partial.
Addendum data/metadata/E908_postfinal_recorder_invocation_addendum.json.

## Preservation and scope

Exact prior raw PDF/XML remain44364143/556821bytes with E907SHA256 bindings,
derivative PDF/original XML source-lineage separate. Raw ignored/localhashbound,
no clone availability promise, forcedadd or LFSchange. No network/sourcecopy,
render/OCR/text/image/content/title reading/model/threshold/native features/
statistics/holdout or marginalia/juniper anchor. E906original-PDF negative and
E904missing-truth acceptance failure unchanged; no calibrated cutoff inferred.
All16originalP0partials/E901technicalnonpass/positive-reportabsence/old missing
originals preserved.47TRAIN/28validation/26FINAL roles/exposures/public-example
exclusions, closedsourcewindows/negative results/raw/checksums/separatewitnesses/
uncertainty/frozenprotocols/splits/LFS/commitmap unchanged. Artifacts/TEMP/cache/
env project-local;64MiBnew-scope cap excludes already retained E907rawpayloads.
No push/publish/contact/cloud/reset. GoalACTIVE toward~1%remaining authorized
replenishedwindow with finish/checkpoint reserve. No language/key/cipherfamily/
meaning/translation or native botanical identity established.

Protocol experiments/E908_LOCAL_PDF_XML_STRUCTURE_PROTOCOL.md.
Final results/E908/v1/independent_audit.json.
Exposure data/metadata/E908_exposure_log.json.
