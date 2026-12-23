# LR064 — Viewer source is preserved; manifest parameters remain unresolved

The single literally linked [institutional viewer module](https://digital.bodleian.ox.ac.uk/static/object-viewer/chunk-vendors.js) is retrieved completely as 541,273 inert bytes, SHA256 f9d8f6f677f08bbe8a7aef40ca7e9155120ffdf858fe90bed3ca697e56530f31. Both saved object pages identify that exact module. Independent receipt and route checks pass; production/audit guards are clean. A separate primary web open cannot render the JavaScript response; that failure remains alongside the successful raw GET.

P1 passes. P2 remains NOT READY under the bounded review: the source shows a manifest-fetch action that needs a supplied manifest identifier, but the retained snippets do not establish where that identifier comes from. The first snippet explicitly names a separate application asset. A future limited review can follow that literal dependency or trace metadata content negotiation. No derived API/manifest endpoint has been requested.

Full registered term counts are retained; only the first 24 source-order snippets are inspected. Generic framework occurrences consume some of that budget. The absence of a useful parameter construction in those snippets does not establish its absence from the complete module. No JavaScript is executed, no image requested or viewed, and no script resemblance, ancestry or language inference follows.

## Plain-language explanation

**Question.** How does the library's viewer obtain the historical manuscript image list?

**Approach.** We saved the one program file explicitly linked by both catalog pages and read limited sections as text.

**Findings.** It contains image-list loading logic, but that logic needs an identifier supplied elsewhere. It also names another application file.

**Limitations.** We have not yet obtained a leaf image or compared handwriting. This is source-access work, not decoding evidence.

**Next step.** Trace that explicitly identified dependency or metadata parameter within a new fixed request budget, keeping the same two manuscripts.
