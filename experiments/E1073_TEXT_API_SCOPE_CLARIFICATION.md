# E1073 — Prospective text-API exposure clarification

Before qualification, freeze or actual source request. Original protocol retained.
No target, extent, cap, prediction, source fallback or admission gate changes.

Only the first1..min4pages' ordinary embedded-text APIs are invoked, plus whole
container identity/count checks. No OCR, image extraction, rasterization or image
display API is requested. Parser/library internal handling of PDFimage/resource/
object streams is NOT_TRACED. Do not claim universal zero internal image decoding
or zero reading of unselected PDFbytes merely because no image is output and no
unselected page-text API is invoked. Full sourcecontainer bytes are acquired and
hashed; only selected textwitnesses can be displayed. This distinction preserves
the protocol's stated intentional source extent without inventing an OS/library
attestation. Both text witnesses remain separate and physical text completeness
is NOT_VERIFIED. No source input or scientific result exists at this clarification.
