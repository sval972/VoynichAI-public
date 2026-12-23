_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E721 — Physical-role inspection not run after local network refusal

16 October 2026. Preserved acquisition failure, not a negative physical result.

## Plain-language explanation

**Question.** Can the first fixed herb-label candidate be located in the actual
page image and linked to a bounded pictured object?

**Approach.** Select the first existing candidate before viewing pixels, fix its
one library image, and permit one request followed by one whole-page inspection
only if the exact source passes all checks.

**Finding.** The request was blocked by local socket permissions before any
HTTP response. No image was received or viewed, so the physical questions were
not tested. This says nothing about the label, the library's availability or
the possibility of reading the manuscript.

**Limits.** Source metadata and transcriptions can identify a candidate without
certifying its physical location or meaning. The page was seen in earlier
project work, so even a future inspection must be declared as primed.

**Next step.** Close this failed request scope. A separately registered offline
source check can use the already retained original for this exact page and its
earlier approved page boundary. Preserve this failure and avoid a download retry.

## Exact selection and preserved outcome

The [protocol](../experiments/E721_FIRST_CANDIDATE_PHYSICAL_ROLE_PROTOCOL.md)
fixed the first unchanged E719 candidate: f88r.13, nominal Lf, physical TRAIN
group f88. Both raw witness records and the source-order cue were frozen before
the request. It is the eighth nominal label in each source's page listing;
that is not automatically physical reading order.

The retained Yale metadata identifies one canvas at index160, image1037112,
declared2714×3735, with one full JPEG URI. Eight selector correctness fixtures
pass. Earlier E045 logs record page/crop exposure and an approved page envelope;
neither earlier viewing nor two agreeing transcriptions supplies independence.

The one attempted GET raised URLError caused by WinError10013 PermissionError.
The full cause/context graph is retained. There was no HTTP status, response
body or entity stream; the proposed raw path is explicitly nonexistent, not an
empty placeholder counted as a source. No source decoding, admission or view
its guard reports no physical disk events and no storage stop.

The [independent audit](../results/E721/v1/independent_audit.json) checks the
first-candidate identity, original manifest-to-inventory metadata, source
coordinates/order cues, timing, single attempt, missing response/body and
zero views. This does not test endpoint availability or certify any visual
judgment. This source-acquisition scope is CLOSED, without alternate route,
leaf, resolution, format or retry. No protected text, model, GPU/Azure,
installation, reset, external contact or publication was involved.
