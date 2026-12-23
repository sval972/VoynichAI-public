# E468 — Multi-codepoint unit views remain lossless and fail a literal single-codepoint length assumption

P1/P2/P3/P4 pass within the declared engineering scope. All388immutable source records retained,380nonempty,388,713REFERENCE_TRAINwords under the unchanged E193stored view. Three derived groupings preserve every exact spelling. No source re-tokenization, header pooling, closedCAL/FINAL or native text/image access.

| Filename metadata | Words | Codepoint units | Base and mark units | Restricted virama units | Words with multi-codepoint base and mark groups |
|---|---:|---:|---:|---:|---:|
| udhr-san.txt | 718 | 5590 | 3326 | 2644 | 646 |
| udhr-nep.txt | 752 | 4169 | 2631 | 2239 | 687 |
| udhr-hin.txt | 1178 | 5133 | 3135 | 2753 | 1064 |
| udhr-mar.txt | 904 | 5518 | 3343 | 2806 | 821 |

All four filename-labelled Indic leads contain BASE_MARKmulti-codepoint groups, and the restricted Devanagari virama rule further reduces unit counts in allfour. A source-defined opaque group can expand to multiple literal codepoints; requiring one plaintext codepoint for that group cannot reproduce those exact paired words. This refutes only that literal length-preserving mapping for this engineered representation. It does not establish physical glyphs, phonemes, a complete orthographic-syllable parser, a native mechanism or a language. Other388document outcomes are retained exploratory diagnostics without rankings/probabilities.

CODEPOINT is the old literal per-codepoint basis. BASE_MARK groups a nonmark with followingUnicodeMmarks and retains leading orphanmarks separately. DEVANAGARI_VIRAMA applies only the fixed U0915–U0939consonant/head and terminalU094Dadjacency rule; it is deliberately restricted and not claimed complete writing behavior. Original source words/normalization/roles are never replaced. Sorting exact groupstrings to assign opaqueIDs is a supplied engineering codebook; its inverse concatenation is NOTunknown-key discovery or learned reading ability.

Ninefixtures include2,343small-string/three-view roundtrips. Independent prefix grouping and key/source reconstruction audit agrees on1,166,139word-view reconstructions/roundtrips and5,804,543groupboundaries. ProducerUnicode15.1.0and auditor15.0.0agree on every actual group, with versions retained rather than silently changed. Both share source spelling/Unicode concepts; no independent text or paleography claim. Empty/long/variantrecords retained, relatedfilename labels notindependentlanguages. ModernUDHRgenre/time doesnotreplace period handwriting requested forH012.

Producerbody10.14seconds/guard13.03seconds, auditguard15.00seconds,1,504,059derived compressedbytes plus ledgers/checkpoints. Physicalguards clean, source/version hashes unchanged. No native/protected/class values, new dependency/fonts/downloads/model/GPU/Azure/contact/publication/reset.

Inference: simple unit-to-codepoint failures must be scoped to the actual unit/encoding model, consistent with E414/E416's limited interpretation. Compound/contextual writing controls can preserve literal text while changing unit lengths and inventory. This is a mechanism sanity check, not support for Hindi as Voynich plaintext. Semantic anchors and physical source units remain necessary; no translation proposed.

Next keep this control result while testing constrained decoder behavior and separately specified illustration-label roles. The calendar proposal needs central captions separated from peripheral labels; narrow capacity tests can reject some fixed role/code models without rejecting calendar-based decipherment broadly.

## Plain-language explanation

**Question.** Could one encoded unit stand for several computer characters, even in readable text?

**Approach.** We kept known reference words unchanged, formed fixed groups of their components and gave each group a number. Every numbered sequence had to reconstruct the original spelling.

**Findings.** The groups remain lossless, and many contain several characters. A rule allowing only one character per group would fail on those known examples.

**Limitations.** These are software-defined groups, not certified handwritten letters. The decoding key was supplied rather than discovered. This does not show that Voynich uses these rules or identify its language.

**Next step.** Use such known-answer controls when testing more flexible decoding rules, while continuing to require reliable manuscript units and meaning-based anchors.

[Protocol](../experiments/E468_REFERENCE_COMPLEX_UNIT_CONTROLS_PROTOCOL.md), summary, independent audit.
