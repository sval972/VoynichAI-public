# LR102 — Pre-body extraction-tool amendment

16 October 2026, after two failed executable-discovery assertions and BEFORE
article body extraction/review or rendering. Original source/protocol/code/
failure artifacts remain unchanged. No new source request, version or outcome.

Actual installed bundle has Poppler pdfinfo.exe and pdftoppm.exe, but NO
pdftotext.exe. Both earlier attempts stopped before metadata/text extraction.
The original claim that a restricted PATH caused the lookup failure was an
incomplete inference; explicit path lookup also fails for the missing binary.
Preserve that original diagnostic and this correction, rather than edit history.

Use the already installed bundled Python/pypdf for text extraction, with exact
version/signature/runtime paths retained. Keep existing Poppler pdfinfo for
metadata and pdftoppm for150dpi fullpage visual checks. No installation or
network. Do not claim pypdf text/layout is an exact visual transcription.
Retain per-page text and actual read scope; use planned complete-page visual
checks for notation. This changes extraction tooling, not the fixed paper,
expected41pages, view cap6, topical selection or scientific review questions.

Use additive data/processed/LR102_paper_text_v3 and receipt_v3; preserve empty
v1/v2directories and original scripts. Source hash stays
47b849c99dd59dea87b0ba86db48bcbe37d08f7203d8a16ab2f772c790dedf55.
All temp/cache/output insideproject. Freeze amended code before execution.
