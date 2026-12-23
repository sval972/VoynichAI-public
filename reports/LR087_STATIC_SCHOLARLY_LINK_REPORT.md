# LR087 — Source HTML retained; explicit folio links agree

The single permission-correct request returned HTTP 200 and 130,591 HTML bytes. The body, headers, timestamps, URL and SHA-256 are preserved. This resolves LR086's local runtime access limitation without changing or deleting that failed attempt.

All 101 static anchors are independently reproduced with a separate regular-expression extraction after script/style removal. Three selected anchors lead to two distinct targets: the manuscript landing view and two matching references to the selected folio. No HTML base element changes link resolution. The acquisition code differs from LR086 only in artifact identifiers; its original parser fixtures remain applicable.

The [scholarly source](https://medimanus.chs.harvard.edu/app/en/phyteikon/plantrep-2180) explicitly points both selected entries to [Gallica view f15](https://gallica.bnf.fr/view3if/ga/ark:/12148/btv1b52509195s/f15). The separately linked manuscript landing view is f1. These are viewer routes, not verified image endpoints. No linked page or asset was requested in LR087, and image rights remain unverified.

The request and scope are closed. No new pixel, caption reading, species identification, Voynich hypothesis, corpus admission, protected exposure, GPU, Azure, publication, contact or reset. Storage guards clean. Next: a separate bounded HTML-only check of the two explicitly linked library views, preserving MIME rejection and forbidding asset inference or pixel requests.

## Plain-language explanation

**Question.** Can we reliably trace the documented names to a particular manuscript page?

**Approach.** I saved the scholarly webpage and checked its links using two different parsing methods.

**Findings.** The two selected entries link to the same library view, and the original webpage is now preserved.

**Limitations.** A valid-looking link does not prove that we can obtain a usable image or read the caption. The names were already known to this observer.

**Next step.** Check the library's page metadata and access terms before any image test.
