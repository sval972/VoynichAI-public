_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR160 — A fixed original-PDF locator; date and edition still conflict

19 October 2026. Registered `f1677a9b2`, qualified release `7475d861f`.

## Plain-language explanation

LR159 selected the first eligible catalogue identifier without claiming its
edition. We now inspected only that item's metadata and file descriptors.
The item date is 1787, but its description says the rare-book collection holds
volume 3, published in 1790. The explicit volume and year fields are absent.
This reinforces the earlier warning that catalogue dates can describe a series
rather than the scanned volume. Neither value replaces the other, and the
physical edition remains unverified until a later title-page check.

The item describes a Google digitization with Harvard University as contributor.
It lists one eligible original PDF, 4,008,040 bytes, with declared MD5 and SHA1
checksums, and a separate derivative scan-data XML file. These are exact
locators for a possible later acquisition. We have not fetched either file,
seen any plate, confirmed a printed name or run a model. The source's image
count and scanning-resolution fields are metadata, not measured PDF properties.

The registered prediction held: an eligible original-PDF descriptor exists.
Next, separately register acquisition of this exact PDF and optional scan-data
file with their expected sizes and checksums. Only after byte identity checks
should a separately frozen metadata/title-page/plate review resolve the edition
and assess control images. We will not switch candidates after exposure or
assume 1787, volume 1, color quality, caption ownership or botanical truth.
A later printed-illustration control would still leave medieval relevance and
training overlap uncertain; it cannot establish a Voynich plant or translation.

## Exact metadata and source claims

One exact public GET to
[the selected item metadata](https://archive.org/metadata/botanicalmagazi00unkngoog),
HTTP 200, 5,896 retained entity bytes. No redirects, retries, alternate item,
headers/client/route, authentication, cookies or file followup. Raw entity,
headers, transfer/error records and exact hashes are under
`data/raw/external_methods/LR160/` and `results/LR160/v1/run/`.
Existing ignored-raw policy remains; no Git-clone availability claim.

The source identifier is `botanicalmagazi00unkngoog`; fifteen unique file names
were returned. One PDF and one scan-data descriptor match the fixed projection
rules. No other catalogue candidate was inspected. Date `1787`, missing year/
volume, and description `Rare Book Collection: Vol. 3, published in 1790`
remain distinct. Publisher is `[S.l. : s.n.]`; language `eng`; Google identifier
`SvQWAAAAYAAJ`; imagecount `229`; ppi `600`. These are source fields, not verified
physical properties. Rights/license fields and restriction flags were absent;
absence is not access or reuse clearance.

| Source file descriptor | Size | MD5 | SHA1 |
|---|---:|---|---|
| botanicalmagazi00unkngoog.pdf | 4,008,040 | 2483765bcc14ddb9b1d9b1ea7649504c | 5997d23c33e83cd2efcaeb2f0a84a4bf8ffd3f1a |
| botanicalmagazi00unkngoog_scandata.xml | 68,828 | 02afbdedd83e58e86ec35ccb86106100 | ce7f16a340155fd1dfaf5a6dcfdbb95890d57392 |

PDF source `original`, format `Image Container PDF`; XML source `derivative`,
format `Scandata`. Raw size strings are preserved separately from parsed
integers. The future canonical PDF URL in the one-time projection was not
followed. Declared checksums are source-server metadata, not downloaded-byte
verification, signed provenance, malware safety or an independent checksum
oracle. The XML derivative is a separate artifact, not another witness to
botanical identity. No file was executed, parsed, rendered or viewed.

## Qualification, reading and gates

81 listed source-free checks, 13 unchanged HTTPResponse framing tests, seven
staged driver/checker cases, three actual owned process controls and five
actual strict-byte reading-receipt cases passed. Cases include duplicate names,
file-count mismatches, original/derivative distinctions, restrictions, unsafe
PDF basenames, malformed sizes/checksums, first-returned selection, descriptor
caps, missing/failed stages, deadline and corrupted analysis. Missing fields
remain distinct from source null values. Qualification external requests zero;
staged network receipts synthetic. Independent entity checking precedes
producer parsing; independent selection does not import the producer.

Original independent final ran once before reading and passed scoped
provenance with 217 bindings. One original 3,359-scalar ASCII metadata projection
was fully read and paired COMPLETE. No second view or alternative extraction.
Closure separately checks post-final records, final process/guard, completed OP
logs and original bindings. All actual owned children ended and storage guards
were clean. Shared standard libraries/one source are not independent historical
or botanical verification. Selected runtime fingerprints are not a full
environment/trust-store inventory; client EOF is not strict wire-framing proof.

P0 `PASS_SCOPED_PROVENANCE`; P1 `SELECTED_ITEM_METADATA_ONLY`;
P2 `ORIGINAL_PDF_LOCATOR_ONLY_CONTENT_UNVERIFIED`;
P3 `NO_FILES_IMAGES_MODEL_NATIVE`.
Eleven historical actual P0 partials unchanged. Bounded history UNKNOWN was
supplemented with manual known-candidate history; no first-use, pristine or
independent-book claim follows.

## Protected scope

No book/PDF/XML/OCR/image, weight/code/model file, installation, inference,
training, GPU or Azure. No local native/protected body/image, feature/statistic,
training/calibration or holdout evaluation. E847 conditional public validation
unverified, no pristine claim. Old source/access/reader/crop scopes remain
closed. Separate witnesses, raw checksums, uncertainty, frozen results, split
roles/logs, LFS policy and local commit mapping unchanged. No native language,
cipher family, key, botanical identity, meaning or translation established.
