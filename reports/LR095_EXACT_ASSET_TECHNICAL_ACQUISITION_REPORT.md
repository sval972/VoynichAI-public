# LR095 — Exact image request retains a prefix but is incomplete

16 October 2026. Technical acquisition FAILED; no verified full image, visual
reading, species identification or manuscript meaning.

## Plain-language explanation

**Question.** Does the corrected downloader let us safely acquire the exact
previously selected image without changing the leaf or searching for a plant?

**Approach.** Make one separately registered request to the same image URL,
saving chunks as they arrive. Admit the image only after a clean transfer and
the required checks. Preserve the earlier failed attempt unchanged.

**Finding.** The connection again ended incomplete. The corrected path saved
2,162,688 bytes rather than an empty file. The full image was not admitted or
opened. The registered one-request scope is closed; no alternate route was
used.

**Further limitation.** Python can wrap a read error inside another error.
The outer error may not include bytes held by the inner one. Our current
helper records the outer error only. We cannot determine whether this specific
attempt had additional inner bytes because that exception chain was not saved.
The preserved prefix is verified; complete capture of every internal byte is
not established. The earlier finite tests remain valid for direct errors.

**Next step.** Qualify real HTTP framing and error chains before any further
network acquisition. The already-valid overview is a separate retained source;
a new overview-only question could assess its limited readability without
another download or an expanded visual budget. Neither path may silently
turn these failed full transfers into successful caption controls.

## Actual outcome and provenance

The [protocol](../experiments/LR095_EXACT_ASSET_TECHNICAL_ACQUISITION_PROTOCOL.md)
precedes the new code and one GET. It uses the unchanged f106v full-resolution
URL from E714; no Range request, new query parameter, service, format, resolution
or leaf was used. HTTP200/image-jpeg headers were received, but the stream
terminated with IncompleteRead and no observed EOF. Its outer partial was empty;
all bytes returned in prior complete read calls were already written.

The retained prefix SHA256 is
`18d0f870b577961160a4447158b5c2075d7851a242e9e40045a080406d691927`.
It is a response prefix, not a verified complete JPEG. No decoder or visual
analysis was invoked, and no `full_verified.jpg` was created. Source headers,
time, URL, transfer receipt, bytes and checksum are preserved separately from
E714. The original valid overview and the original lost-partial failure remain.

## Installed-runtime finding and scope correction

After the second incomplete transfer, a local source inspection preserved the
installed HTTPResponse methods, interpreter version and source-file checksum.
The `_read_chunked` method can rethrow its accumulated chunks as an outer
IncompleteRead while retaining an inner IncompleteRead as its cause. The
inner `_safe_read` exception can contain additional bytes. This is an observed
code behavior and a possible preservation gap; the actual LR095 cause chain
and any extra byte count are UNKNOWN, not presumed zero.

OP004's tests cover direct error partials and exact finite byte/status cases.
They did not exercise actual HTTPResponse chunk framing or nested causes.
Its claims must therefore stay at that tested interface, not complete handling
of every layered HTTP transport. Original tests, report and frozen helper are
preserved; this explicit limitation is additive, not an overwritten success.

## Audit, closed scope and decision

The independent mechanical audit verifies the exact requested URL, retained
prefix length/hash, outer exception fields, false completion/admission gates,
absence of verified-image/visual output and the local source witness. It
does not decode an unadmitted payload or certify missing bytes. The single
request and audit guards close normally without physical storage events.
Network failure is distinct from the previously observed disk error class.

No retry, new crop, new plant, alternate image, protected/native text, GPU,
Azure, installation, reset, contact or publication occurred. The same original
leaf and six-view maximum remain fixed, with zero visual views consumed.
The source's country-qualified usage declaration remains as recorded in LR094.
Do not infer a source-wide outage, legal clearance, unreadable caption or
unidentifiable plant from this failed request. This technical scope is CLOSED.
