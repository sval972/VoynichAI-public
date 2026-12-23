# LR063 — Static source pages do not expose the required manifest routes

Both fixed institutional pages are retrieved completely: 13,727 bytes for [MS. Sansk. e. 56](https://digital.bodleian.ox.ac.uk/objects/2b276db3-7815-4ec3-b3a4-e3cdf7058621/) and 13,882 for [MS. Ind. Inst. Sansk. 109 (R)](https://digital.bodleian.ox.ac.uk/objects/f6e2a7fa-dba5-44fc-accb-3d376ea29106/). Exact bytes, hashes, timestamps, headers and URLs are retained. Neither contains a qualifying explicit institutional JSON-manifest URL under the frozen rule. No manifest request or image request is made; no source pixels are viewed.

P1 source/fixture preservation passes. P2 manifest readiness and P3 leaf-route readiness fail. Nine fixtures pass, and independent byte/span/URI reconstruction reproduces the result; the declarative URI/label grammar is shared. Production and audit guards are clean. The two additional primary web opens retain one minimal page representation and one timeout. The direct HTTP successes do not erase that timeout.

The saved HTML declares an object-viewer application and explicitly names its module asset. This explains a possible route for a separately bounded client-application source review; it is not permission to invent a manifest endpoint. The current absence is specific to static HTML and the frozen JSON-URL criterion. It does not show that institutional images are unavailable or refute the Indian-script clue.

LR057's earlier selection, tentative dates, named scripts and limitations remain unchanged. H012 has no new shape evidence. A future source-readiness step can inspect the explicitly linked application asset or documented viewer controls, then freeze a leaf before any handwriting assessment. No native corpus exposure, Azure, GPU, researcher contact or publication is involved.

## Plain-language explanation

**Question.** Can we get exact image-list links for the two historical writing samples already selected?

**Approach.** We saved both museum/library pages and checked only their written links, without opening images.

**Findings.** The pages load, but their initial text does not include the image-list link our fixed method requires.

**Limitations.** This is a website-access limitation, not evidence for or against resemblance to Voynich. No handwriting comparison has happened.

**Next step.** Check how the institution's viewer obtains its image list, using a new limited source check and the same two manuscripts.
