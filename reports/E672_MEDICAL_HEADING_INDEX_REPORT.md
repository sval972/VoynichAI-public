# E672: the admitted medical text has no explicit heading-like markup

## Plain-language explanation

**Question.** Can the medical source supply an explicit catalog of named
entries, which might later help investigate historical terminology?

**Approach.** Preserve every source line and inspect all lines for the fixed
heading marker convention. Link any candidates to the already audited word
index, without guessing names from prose or changing tokenization.

**Findings.** The full 3,702,592-byte source has 29,364 physical lines and zero
body lines beginning with the declared ### marker. Consequently the title
candidate catalog is empty. All bytes and all 763,320 original spans replay.
This is a useful negative: this digital version does not directly give us the
explicit title list that this route required.

**Significance.** We avoid mistaking a large word list for a verified plant-name
dictionary. Recovering entry names would require an independently justified
structure or another explicit source. The existing medical vocabulary remains
valid for its limited development/control role.

**Limitations.** Absent markup does not mean the original book lacks entries,
or that names never occur in its text. We have not searched arbitrary colon,
paragraph or formatting alternatives to manufacture a positive title catalog.
This edition's cleaning, accuracy and item-rights uncertainties remain.

**Next step.** Close this marker-based extraction route. Pursue independently
documented labeled botanical/medical sources with an explicit image/text link
and adequate image resolution before proposing new semantic anchors. Preserve
the generic source-line index for future source inspection; no current decoder
or native-word interpretation changes.

## Exact inventory and verification

There are 29,327 body lines, 36 complete header-region lines and one line
crossing the existing byte1362header/body boundary. That crossing is retained;
it is not an error repaired by moving the source boundary. The file has29,363
LF endings and one unfinished final line. No CRLF occurs in this source.
Every line stores original text, byte interval, physical line number and hash.
The empty candidate catalog is explicit and preserved.

Twelve fixtures and2,048seed672source-free documents qualify Unicode byte
offsets, LF/CRLF/no-final-newline, header/body crossings, marker variants and
unparsed forms. Independent manual scanning imports no producer. Source audit
reconstructs all original bytes, checks every line/region/candidate and replays
all E651 spans against raw slices. No automatic semantic-name certification
is performed. All three registered source-fidelity predictions pass; semantic
title availability is a retained negative, not a new language exclusion.

Code/qualification/source freezes precede their declared audits. Four guarded
CPU stages finish in seconds, physically clean. No native/protected text or
images, source replacement, new lexicon, GPU/Azure, downloads, publication or
researcher contact. Zero candidate consultation occurs because none exists.

[Protocol](../experiments/E672_MEDICAL_HEADING_INDEX_PROTOCOL.md),
inventory,
independent audit.
