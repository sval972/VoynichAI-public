_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E677: mostly matching answer editions, with explicit ID and line differences

## Plain-language explanation

**Question.** Are the newer Copiale answer files equivalent to our older source,
and do their published split labels keep the same page IDs apart?

**Approach.** Preserve every byte and match exact page-line identifiers. Compare
literal text first, then two separately declared whitespace diagnostics. Keep
invalid IDs, missing rows and changed text rather than guessing a match.

**Findings.** There are1744unique exact-ID pairs. All differ literally because
the older source retains outer layout;1729agree after trimming only outer
spaces/tabs and15still differ. Another69author rows have noncanonical IDs such
as `c100-1`and remain outside the registered numeric grammar. There are75old-only
canonical IDs and one author-only canonical ID. Every one of1819old and1814new
rows remains represented, including invalid rows.

**Significance.** The new file is strongly related to the old answer, but is
not an interchangeable literal target. Small-looking row-count differences can
hide ID conventions and line changes. This protects later model comparisons
from being credited or blamed for differences in the supplied answer edition.

**Limitations.** Exact ID matching is a declared correspondence hypothesis,
not manuscript-image truth. All15remaining text differences occur on page12,
but we have not repaired or realigned it. The69prefixed IDs are retained, not
silently treated as pages100–103. Neither answer is certified correct by their
agreement. All source splits are exposed development for us.

**Next step.** Keep both versions and these exceptions. A separately registered
diagnostic may test a source-ID namespace interpretation or page12line ordering.
For a supplied-key reader, retain unresolved signs/context and all answer
differences; do not train against a silently “cleaned” edition.

## Complete frozen comparison

|Status|Rows/IDs|
|---|---:|
|Older source rows|1819|
|Author manifest rows|1814|
|Author rows invalid under canonical numeric-ID grammar|69|
|Unique exact-ID pairs|1744|
|Old-only canonical IDs|75|
|Author-only canonical IDs|1|
|Duplicate canonical IDs blocking pairing|0|
|Union canonical IDs|1820|

|View, on1744unique pairs|Exact|Different|
|---|---:|---:|
|RAW_PAYLOAD(primary)|0|1744|
|ASCII_OUTER_TRIM|1729|15|
|NONLAYOUT|1729|15|

The primary retains all payload characters after removing only line delimiters.
ASCII_OUTER_TRIMremoves outerASCIIspace/tab only. NONLAYOUTdeletesUnicode
whitespace. Neither edits case, marks, punctuation, logogram placeholders,
braces or Unicode composition. Equal counts for the two diagnostics do not
make them independent evidence or license a target rewrite.

The15changed canonical pairs are12-3through12-17. The sole author-only numeric
IDis12-18. All69invalid IDs belong to the source testfile and use c100/c101/
c102/c103prefixes. Outside those four numeric page groups, old-only IDs are
8-18,22-18,68-17,68-18,104-17and105-6. These observations are not a newly
adopted source-IDalias or fuzzy line correspondence. All exact rows and byte
intervals remain in the full comparison ledger.

## Source split observations

Canonical page IDs are train1–73(73pages), valid74–83(10), test84–99and104–105
(18). Every pair of source split labels has empty canonical-IDand canonical
page-IDintersection. No duplicate canonical ID occurs within a source split.
The69noncanonical source testrows remain separately reported and were not
silently included in that canonical-page test. This does not establish writer
independence, no pretraining exposure or a new blind evaluation for this project.

## Qualification, provenance and limitations

Seventeen fixtures and2048seed677source-free cases pass lossless byte/index/
ID/comparison checks. Cases cover firstTAB, multipleTABpayloads, UTF8multibyte
text, CRLFandEOF, literalBOM, invalid/duplicate IDs, inserted/deletedrows,
internal/outerwhitespace, case and hash markers. No invalid IDsilently qualifies.

the parent result directory was absent. The original failure/guard is retained;
a recorded wrapper creates the registered parent and reruns identical frozen
code/seed. No scientific parser/comparison change or source-based repair.
This logical filesystem precondition failure is not a physical disk event.

Independent audit imports neither producer parser nor comparator. It replays
all2048qualification cases, all93444author source bytes, all89504older answer
bytes, old page/row ordinals, candidate-pair/rawbyte references, every comparison
projection/status and split intersection. Shared standardUTF8/JSONprimitives
are disclosed. P1losslessness/P2complete source retention/P3nondecipherment
scope pass. Complete interchangeable-target readiness fails as documented.

Code, qualification, input and result freezes precede comparison/audit. Both
source versions and legacy indexes remain unchanged. All monitored CPUstages
finish in seconds with clean physical storage guards. No protected/native
text/image exposure, source download, decoder/training/LM, GPU/Azure, package,
contact/publication or reset occurred.

[Protocol](../experiments/E677_AUTHOR_MANIFEST_SOURCE_FIDELITY_PROTOCOL.md),
complete exact-ID ledger,
independent audit.
