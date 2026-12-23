_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR110 — Fixed institutional route search remains NOT_READY

16 October 2026, America/Chicago. COMPLETE/CLOSED. P0 PASS; P1 NOT_READY;
P2 NOT_ASSESSED. No physical image, caption reading or native crib established.

## Plain-language explanation

**Question.** Can we identify a library-documented image route for the previously
selected medieval drawing whose catalogue reports Castor and Pollux labels?

**Approach.** Before searching, fixed the manuscript, two queries and a requirement
for an exact institutional route. Retained every returned result and checked the
source identities separately. No image or manuscript was opened.

**Finding.** The first query returned twelve unrelated transcription/translation
service pages; the second returned no results. None supplied the required route.

**Limitations.** This is a failure of this bounded discovery procedure. It does
not demonstrate that the library lacks an image or that the catalogue is wrong.
Search recall is unknown. No broader source-availability inference is justified.

**Next step.** Close this access branch. Further work needs a distinct evidence
question with an independently documented source, rather than guessed endpoints
or more queries aimed at turning this result into success.

## Evidence and verification

The [preregistered scope](../literature/notes/LR110_institutional_anchor_route_protocol.md)
was committed as 8ecef1d00 before discovery. The earlier LR108 viewer failure was
not retried. Two queries, zero opens/clicks/finds, zero image views or ordinary
HTTP downloads. All twelve returned service URLs have other source identifiers;
no candidate met manuscript-and-route criteria. The second fixed query returned
an empty result. No source substitution followed.

Frozen evidence preserves all ranked
exclusions, returned-record SHA256 bindings and the negative decision before this
report. A separate line-scanner, importing no producer code, reconstructed all
twelve title/URL pairs, verified source identifiers and hashes, checked exact
queries/caps and retained P1 NOT_READY/P2 NOT_ASSESSED. The
independent audit passed. This is a
measurement code changed; no solver or corpus producer was invoked.

The complete managed tool returns are retained under `literature/notes/LR110/`.
They are rendered search outputs, not original HTTP entities or manuscript text
admitted into a model. The first query's [institutional service hit](https://services.cudl.lib.cam.ac.uk/v1/translation/tei/EN/MS-ADD-10067/i70)
illustrates the wrong-manuscript identity; it does not support the requested
Emmanuel70 route. No native/validation/test body, cloud, GPU, install, reset,
publication, contact or push was used. All prior source/result bytes stay intact.
