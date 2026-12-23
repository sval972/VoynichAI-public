# E1090 — Owned nested-form font coverage diagnostic

## Plain-language explanation

**Question.** Can a font hide inside a reusable PDF graphic object from one of
our two font inventories? This matters before trusting a source-font gate.

**Approach.** Register three tiny synthetic two-page PDFs before generating
them. Use one ordinary page-font control and two nested graphic objects, with
one standard font and one invented unembedded font. Freeze the original E1089
reader code unchanged, qualify typed predicates using hand records, preserve
whole fixture bytes/checksums, check their literal object/resource relationships
separately, then run fresh pypdf and MuPDF metadata readers under full selected
runtime and code gates. No source PDF, rendering, glyphs or images were used.

**Findings.** The predicted coverage gap is present: the page-level pypdf traversal reports zero fonts and supported True for the owned unsupported nested font, while MuPDF reports that font as unsupported.

**Limitations.** These are three constructed resource arrangements, not a
general PDF-resource traversal proof. The fixture writer and reader A share
pypdf; a separate literal grammar checks only these controlled owned objects.
There is no outside paleographic or semantic observer, no real source-font
assessment, and no claim that the actual E1089 source contains nested fonts.
The earlier successful engine cases remain successful for their tested scopes.

**Next step.** Keep E1089 source stages held. If a gap is established, preserve
its frozen release and use an explicit prospective amendment/new qualified
release before any source font/render/view callback. Either independently
inventory the supported resource graph or refuse unsupported graph structures
before admitting fonts; do not silently call a page-level subset all fonts.
No source result or observer criterion may be changed after seeing source data.
This software measurement finding does not identify Voynich units or meanings.

## Complete bounded metadata

```json
{"E1089_source_stages_still_held":true,"P0":"PASS_SCOPED_PROVENANCE","all_owned_children_ended":true,"owned_literal_object_oracles_pass":true,"primary":true,"rows":[{"all_fonts_supported":true,"classifications":["STANDARD_FONT_SUBSTITUTE_DECLARED"],"fixture":"control","font_count":1,"role":"A"},{"all_fonts_supported":true,"classifications":["STANDARD_FONT_SUBSTITUTE_DECLARED"],"fixture":"control","font_count":1,"role":"B"},{"all_fonts_supported":true,"classifications":[],"fixture":"nested_standard","font_count":0,"role":"A"},{"all_fonts_supported":true,"classifications":["STANDARD_FONT_SUBSTITUTE_DECLARED"],"fixture":"nested_standard","font_count":1,"role":"B"},{"all_fonts_supported":true,"classifications":[],"fixture":"nested_unsupported","font_count":0,"role":"A"},{"all_fonts_supported":false,"classifications":["UNSUPPORTED_FONT_PROFILE"],"fixture":"nested_unsupported","font_count":1,"role":"B"}],"source_document_APIs":0,"status":"NESTED_FORM_FONT_COVERAGE_GAP"}
```

All actor commands/PIDs/terminals, complete separate inventories, original
synthetic PDFs, hand object references, exact original metadata return and
code/runtime bindings are retained locally. Zero real source PDF APIs, images,
native data/holdouts, external contact, cloud, push or reset. No language, key,
sound, meaning, cipher family, translation or decipherment is established.
