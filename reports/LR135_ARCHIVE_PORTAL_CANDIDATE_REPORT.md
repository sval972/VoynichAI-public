_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR135 — Portal and metadata-read template verified; search syntax still missing

17 October2026. CLOSED. Registration `3577781a3`; qualified code/independent
checker `03c4667ad` before the first candidate open.

## Plain-language explanation

The earlier search did not find the archive's official API instructions. We
therefore tested a developer-portal address as an explicitly unverified route
hypothesis. It opened as the official portal. Following its first qualified
metadata-read documentation link gives the documented way to request an item's
metadata, including its error forms. The portal's returned links contain no
qualified search-API label, so we did not invent a search endpoint or run a
catalogue query. We still have no original journal copy or rule text. The next
bounded trace can inspect the portal's supplied Tools and APIs index for the
missing search documentation, preserving this scope's limits.

## Official documentation admitted within this scope

The opened [portal](https://archive.org/developers/) explicitly identifies itself
as the Internet Archive Developer Portal. The [Metadata API: Read page](https://archive.org/developers/md-read.html)
documents HTTP GET `https://archive.org/metadata/{identifier}`, using an exact
item identifier, with a JSON item-metadata response. It documents an empty array
for some missing-item cases, an `error` field for others, and optional
`extended_err=1`/`errcode` behavior that does not cover every error. Its example
shows a files list with names, sizes and checksum fields. This is a documentation
example, not a response for any historical item or proof of live API behavior.

P1 PASS_PRIMARY_PORTAL_DOCUMENT_IDENTITY_ONLY. P2
NOT_READY_NO_QUALIFIED_SEARCH_API_LINK_IN_PORTAL_RETURN. P3
PASS_DOCUMENTED_METADATA_READ_TEMPLATE_ONLY. Identifier-route construction is
documented; a source payload filename must still come from admitted actual
metadata. No title/year query syntax was inferred from memory or the examples.

## Fixed navigation, correctness and preservation

Two managed actions: one candidate-portal open, then its qualified Metadata API:
Read link13. All42 rendered link occurrences, including duplicates and rejected
labels, are retained in source order. The frozen selector distinguishes the
explicit read label from generic prefixed overview/write/record-details labels;
only the qualified read link is followed. No portal repeat/search/find/additional
child, catalogue/APIquery, ordinaryGET/download/image/OCR or historical rule
argument. Source material describes write/upload operations; none was requested.

Before exposure, eight literal-label fixtures, first-choice/dedup control and
five invalid plans passed. A separate implementation imports no producer and
checks21 bindings, nine exact source anchors, two calls/order/arguments/first
link, actual portal/source role/exposure. All guards including link-check/final
verification, not independent human source review or executed API qualification.

E779's complete challenge bytes and frozen-filter false negative remain closed,
with corrected P0partial/P1P2NOT_READY and original records preserved. No alternate
JSTOR route was attempted. Mentz1912 remains unread; Rose1874 remains publication
metadata only, separate earlier partial edition. No actual copy/collation/rules,
Tilbury attribution or57/67 conflict established/resolved.

All records/checksums/frozenresults/exposure/splitlogs remain project-local. No
native/DCS/CATMuS/protectedbody/newnativeimage/globaldictionary/encoder/fit,
GPU/Azure/install/reset/push/publication/contact. No language, sounds, key,
meaning, translation or decipherment established.
