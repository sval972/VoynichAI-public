# E485 — Full-resolution acquisition refused by declared server dimensions

P1source/fixture checks pass; P2NOT_READY for both full-resolution images. Two infoJSONresponses returned200, total2401bytes, with frozen source dimensions matching manifests. Each explicitly declares maximum response width and height4000, below both full-source dimensions. Under the frozen protocol both image GETs were skipped. Zero JPEGdownloads or views, not a network/diskfailure. [Śāradā info](https://iiif.bodleian.ox.ac.uk/iiif/image/12d7922f-ef8d-4f3b-86f9-2faf0bd2cb87/info.json), [Jainanāgarī info](https://iiif.bodleian.ox.ac.uk/iiif/image/f0c1a23b-1eb2-4b2f-a8b8-903f833c8dcb/info.json).

Ten fixtures pass. Source outputs frozen before independent rawchecksum/JSONaudit. Because its no-image branch originally checked only absence and rawbytes, a separately retained outcome-informed supplement explicitly checks both4000limits and mismatching full dimensions. Original preregistered producer/auditor unchanged. Pixeldecoder conformance is not exercised on these failed sources and is not claimed. Guards2.99/3.09seconds; restriction-audit guard recorded separately, no physical disk events.

The source admits a supported reduced response; the historical clue is not refuted. Next separately register a4000-wide derivative of the same two fixed leaves, using ImageAPI2width sizing as documented in the [official specification](https://iiif.io/api/image/2.1/). Such images must be labelled server-resampled derivatives, never full-resolution originals. Dates, damaged-leaf and primary-role uncertainties persist. No replacement leaf, protected text, modelchange or Azure requirement.

## Plain-language explanation

**Question.** Can we download the selected pages at full resolution?

**Approach.** We first checked the library's stated image limits.

**Findings.** The library caps responses at4000pixels per side, so both full-size requests were stopped before downloading pages.

**Limitations.** This says nothing about the handwriting resemblance or language. No page has been inspected.

**Next step.** Obtain the supported smaller versions of these same pages, clearly recording the loss of resolution.
