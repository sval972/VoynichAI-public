_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E796 — Complete metadata index exposes the listed work's literal page pointer

17 October 2026. CLOSED. Registration `c4348ef49`; code freeze `2233e6bc7`,
before local extraction. Post-response informed; no new GET. P0 scoped PASS.

## Plain-language explanation

**Question.** Can a new parser preserve the empty-object label observed in E795
and expose the volume's complete bounded metadata hierarchy?

**Approach.** Registered exactly that node-label allowance while retaining the
other tree checks. Qualified two implementations and a bounded reader, corrected
a reader wiring error before source execution, and committed the freeze. Parsed
the original response locally, checked it independently, then read its entire
admitted metadata index once in seven recorded chunks.

**Finding.** The index contains208page entries and3node-label entries. One node
label remains an empty object, with its original type and no invented text.
There are190JP2-labelled entries and18URL-labelled contents entries. The latter
include `XVII. Aristotelis Ars Notaria`, literal pageptr string `607272`, filename
`607273.url`. These are source values, not guessed neighboring record numbers.

**Limitations.** Metadata labels do not verify images, physical foliation, work
boundaries, the old shelfmark mapping, author or complete productive shorthand
rules. A `.url` label is not yet an inspected destination. E794 remains failed;
E793's component query remains closed. This data-informed parser is not a pristine
format validation. No original manuscript page, language, actual key, translation
or decipherment has been established.

**Next step.** Separately register descriptive metadata for the first literal
work-label entry. Only a documented, frozen gate may permit resolving its matching
URL-item filename; do not follow a destination or request an image automatically.

## Source and new allowance

Sole original entity `data/raw/external_methods/E794/00_entity.bin`,15,377bytes,
SHA256 `8f46dd75e2103ab88291d040e696cb3c70b44233121adc44c604326dd2e98671`.
No new download, replacement or source re-serialization. The old E794 decoder,
schema result and unready reading plan remain frozen. E795 preview informed
exactly one new schema allowance: nodetitle may be string or exactly empty object.
Arrays/null/boolean/number/nonempty objects still fail. Other tree/resource
assumptions stay fixed. The complete resulting index is
`results/E796/v1/run/00_analysis.json`.

The empty root node label is retained as `{}`, type dict, empty_object_label true,
label pointer `/node/nodetitle`, phrase counts null. It is not an empty string,
zero-occurrence text or discarded uncertainty. Two other node labels identify
the parent title and `Comprende`. All page titles/files/pointers/types/order,
unknown raw fields and exact typed duplicates remain intact.

P1 **RETAINED_COMPLETE_JSON_ONLY**; P2
**TREE_PAGE_SCHEMA_WITH_EMPTY_NODE_LABEL_ONLY**; P3
**PAGE_STRUCTURE_METADATA_ONLY**. The208count matches the earlier preview-informed
expectation, which was not a success gate. It does not mean208original pages or
physical folios. The190JP2 filenames include chart, binding, guards and numbered
recto/verso labels through Carta87v, including the label Carta bianca63v. These
are attributed catalogue labels, not independently viewed image contents.

Entry205 (raw hierarchy `/node/node/1/page/15`) has title
`XVII. Aristotelis Ars Notaria`, pageptr string`607272`, pagefile`607273.url`.
The displayed numeral remainsXVII; the entry's local position is15, not a
repaired sequence number. Repeated VI contents titles remain separate records.
The title gives a metadata-label lead, not Aristotle authorship or witness-text
identity. Filename numeric components never replace pointers or authorize URL
construction by arithmetic. Neither `.url` file nor image filename was followed.

## Verification and reading record

`results/E796/v1/independent_audit.json` reports
**PASS_SCOPED_LOCAL_EMPTY_NODE_INDEX / PASS_SCOPED_PROVENANCE**:46 frozen bindings,
the original source checksum, full independent tree equality,208pages/3nodes/
1empty-object label, chronology, old failed results and clean storage guards.
The checker imports no new producer. Forty source-free tree cases cover old
controls and the precise new allowance, typed duplicates, order, escaped pointers,
Unicode and depth/value/page/index limits. Fixture inputs remain unmutated.

Five payload/chunk controls and an actual source-free reader preparation and
exclusive-directory check passed. Before freeze, inspection found the copied
reader expected a full index in the new audit summary. It was corrected to use
the separately preserved run index; original qualification and additive reader-v2
qualification remain. No actual extraction or reading preceded that correction.
The pre-data note records the issue without rewriting an old result.

The post-audit reading plan contains48,985compact-ASCIIcharacters in7chunks,
covering211records. Every chunk has its own checksum, range, exclusive emission
receipt and terminal clean guard. The complete seven guard-log payloads were
read once in order; no content truncation occurred. Chunk boundaries may split
JSON tokens, but concatenation reproduces the complete index exactly. Source
index hash and total-payload hash are retained in the reading plan. These are

All guarded stages ended zero without Disk154/NTFS140 or stop event. Local CPU
extraction completed within its30secondbound; exact timing is in the run summary.
Zero network requests and original-page/image reads. All exposure is catalogue
structure/label/file/pointer metadata DEVELOPMENT, not manuscript body/OCR/
vocabulary/native/protected/DCS/CATMuS/global dictionary data. Holdouts, separate
witnesses, raw checksums, frozen failures and earlier qualifications persist.
