# E1830 — The fixed catalogue request found no matching edition

## In plain language

We checked one public catalogue record for a second
edition with potentially documented abbreviation expansions.
The goal was to find independent evidence for testing
whether nearby words help choose among plausible expansions.
The fixed query returned an empty list, so we could not
check annotation or context support. This result concerns
the one query. It does not establish that the manuscript
has no edition in any catalogue.

The next test uses existing Voynich training evidence.
It asks whether edited word relatives fall off across
recorded paragraph marks once exact copies are accounted
for, at the same adjacent-line geometry.

## Verification and closure

**PARK_CATALOGUE_ID**. The one public request returned
HTTP 200 with 35 bytes and zero documents. Independent
PowerShell parsing confirmed the count, and its SHA256
matched the captured body. The complete response and
request receipt are preserved. No redirects, alternate
query, document body, definitions, images or manuscript
data entered. The conditional body request is retired.
Freeze `a0fa04227a557e44a382abc4156337010de59202`.
[Protocol](../experiments/E1830_INDEPENDENT_EXPANSION_EDITION_PROTOCOL.md)
and closure.
