# LR099 — The exact API-definition request returned404

16 October 2026. Metadata request only; no article, image or native text.

## Plain-language explanation

**Question.** Does the official machine-readable service-definition URL
document a public full-text route for the identified article?

**Approach.** Make one registered request, preserve its status and bytes, and
admit it only if it is a valid successful service definition.

**Finding.** The server returned404 with a declared and received zero-byte
body. The response was transferred completely, but it was not the requested
definition. No full-text route was established and no article was requested.

**Limitations.** This says what happened at this exact URL and time. It does
not show that the repository, API, article or documentation is generally
unavailable. A successful transport is different from a successful source
lookup. The empty body is genuine here, unlike E714's lost partial image.

**Next step.** Close this request. LR098's conditional full-text request remains
unused and unready under its original documentary-route gate. Preserve that
limit rather than inventing a service declaration or retrying another URL
inside this scope.

## Exact outcome and audit

The [protocol](../experiments/LR099_OFFICIAL_API_DEFINITION_PROTOCOL.md)
precedes the code, twelve source-free XML fixtures and the one GET to
`https://www.ebi.ac.uk/europepmc/webservices/rest/application.wadl`.
The qualified HTTPResponse.read1 path records EOF, declared length0 and the
empty-file SHA256. No exception fragment was present. The independent audit
rehashes source/graph files, checks status/admission/length/URL and confirms
that no parsed API definition exists. XML parsing was not run on an error body.

The raw response/headers/receipt remain in data/raw/external_metadata/LR099/;
outputs and audit are in results/LR099/v1/. No retry, alternative route, linked
document, image or article was fetched. Both storage guards finish without
physical disk events. No source completeness, API correctness, caption truth
or manuscript language is inferred from the twelve parser fixtures. No GPU,
Azure, installation, reset, contact or publication was involved. Scope CLOSED.
