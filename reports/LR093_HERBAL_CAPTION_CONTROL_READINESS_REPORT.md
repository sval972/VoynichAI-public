# LR093 — Two named herbal catalogue leads, with readiness limits

16 October 2026. Documentary review only; no images, new manuscript text,
botanical identification or Voynich word association.

## Plain-language explanation

**Question.** Can a different historical herbal provide a reliable example
for testing how pictures relate to their written labels?

**Approach.** Check two named manuscripts in their owning libraries' catalogues.
Keep a catalogue's description separate from an actual reading of a caption,
and record failed access rather than quietly replacing the source.

**Finding.** The British Library candidate is relevant and has an explicitly
linked digital-manuscript route. The available description does not give us
a verified reading of each pictured plant's caption. The Morgan candidate
also appears relevant in the indexed catalogue excerpt, but the direct page
was inaccessible. Neither is yet a qualified caption-reading control.

**Limitations.** Knowing that a herbal has labeled pictures does not tell us
which words are visible, whether a label belongs to a particular object, or
which modern species the artist intended. Catalogue metadata, handwriting
and modern plant identity are separate evidence layers. These sources cannot
assign meanings to Voynich words merely by resemblance.

**Next step.** Read only the British Library's explicitly linked manifest
metadata in a new bounded protocol. Determine whether it supplies precise
folio routes, caption annotations and image-use provenance before selecting
an image control. Keep the old Greek source budgets closed.

## Documentary findings

The [British Library owner record](https://searcharchives.bl.uk/catalog/032-001983805)
identifies Egerton MS 747 as a Latin medical compilation containing the
Tractatus de herbis, dated approximately 1280–1350, with a Salerno origin.
It describes illustrated text and a sequence of plant pictures with titles
on ff.106v–109r. An explicit digital-content link contains this manifest route:
`https://bl.digirati.io/iiif/ark:/81055/vdc_100058663072.0x000001`.
That route was identified, not fetched. Physical access restrictions are
listed separately from online viewing. The catalogue's text-license footer
does not establish an image license. The cited critical edition and facsimile
are bibliographic leads, not sources we have read or acquired.

The [Morgan owner-record search excerpt](https://www.themorgan.org/manuscript/159345)
identifies M.873 as Compendium Salernitanum, a northern Italian herbal/
encyclopedia dated 1350–1375, with Latin, French and Italian listed. This
corrects any tentative association with a different French herbal title:
the candidate was selected as an unverified shelfmark lead. The direct open
returned 403, so current full-page content, detailed folio associations and
image terms were not verified. The excerpt is not a fresh successful page read.

The old illuminated-manuscripts description route redirected to the library's
[general collection page](https://www.bl.uk/collection), which did not supply
the missing item descriptions. The explicit terms-page request failed through
the tool. Neither failure implies that the underlying material or rights
information does not exist; neither route was retried.

## Readiness gates and decision

| Gate | Egerton MS 747 | Morgan M.873 |
|---|---|---|
| Relevant illustrated herbal | Documented in owner record | Supported by indexed owner excerpt; direct read failed |
| Explicit item-level folio/heading association | Page-range association documented; individual items UNKNOWN | UNKNOWN |
| Literal caption ground truth distinct from inferred species | UNKNOWN | UNKNOWN |
| Direct image/folio route | Manifest route identified; individual canvas not verified | UNKNOWN |
| Item image access/reuse provenance | Online-viewing route documented; image-specific statement UNKNOWN | UNKNOWN |
| Qualified control ready | NOT READY | NOT READY |

No candidate passes all gates, so the preregistered prioritization rule selects
no image control. Following an explicit metadata dependency is the next scope,
not a license to search for a convenient plant or reopen a blocked Greek asset.
Owner descriptions are useful but may incorporate shared scholarly attributions;
they are not independent physical or botanical validation.

## Preservation and verification

The [protocol](../experiments/LR093_HERBAL_CAPTION_CONTROL_READINESS_PROTOCOL.md)
was registered before two search queries and four page opens. The fixed budget
is exhausted and CLOSED. Three serialized tool-return records retain every
request, result, redirect and error under literature/raw/LR093/. These are
UTF-8 tool representations, not claims to original HTTP response bytes. No
image, thumbnail, IIIF asset, new source corpus or native text was fetched.

The local documentary audit checks request counts, named candidates, source
strings, route and errors against the retained returns and freshly hashes all
new raw files. It establishes traceability within the read scope; it cannot
certify an unseen caption or modern species. No scientific numerical code was
changed. The report manifest links older checkpoints without claiming a fresh
byte check of the entire historical archive. No GPU, Azure, reset, researcher
contact or publication was used. Existing source versions remain unchanged.
