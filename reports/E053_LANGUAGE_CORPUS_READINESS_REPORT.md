# E053 - Four known-language text sources ready for scoped extraction

## Plain-language explanation

To test the Hebrew clue fairly, we need texts whose languages are known. Otherwise a program can always name the closest candidate without showing that the choice is reliable. We found reusable Hebrew, Arabic, Latin and English biblical editions, preserved their exact versions, and checked the same two short passages in each.

All four are ready for a carefully specified extraction step. They are not yet ready for a language-identification experiment. The source audit caught important traps: the English edition has Hebrew inside footnotes; the Hebrew edition has English editorial notes and two explicitly Aramaic words in Genesis. Counting everything visible in the files would contaminate the supposed language samples. Hebrew word tags also contain slash-separated morphology, and Latin uses ligatures such as ae written as one character.

The next step is a tested parser that separates the main text from notes while preserving every omission and alternative reading. Then we can freeze normalization and known-answer tests. These editions are useful controls, not proof that Voynich is biblical, Hebrew, or written with the same spelling conventions. No language comparison or native holdout analysis ran in this audit.

## Sources and gates

[Protocol](../experiments/E053_language_corpus_readiness_protocol_v1.md) froze four language slots, four initial queries, primary-source decisions and byte limits. The first candidate family in each slot was sufficient; no replacement family or language was selected. All five documentary/data gates pass: edition identity, explicit local text-use rights, machine identifiers, inspectable original orthography/markup, and at least five book groups. A pass means acquisition readiness, not historical comparability or benchmark validity. Gate ledger.

| Language | Exact scoped source | Version policy | Text/annotation rights |
|---|---|---|---|
| Hebrew | Open Scriptures Hebrew Bible, WLC-based OSIS | Commit3d15126fb1ef74867fc1434be1942e837932691f,27Aug2024 | WLC base public domain; OSHB annotations CC BY4.0 with attribution |
| Arabic | eBible Arabic Van Dyck, standard Arabic translation | Acquired ZIP SHA and UTC; package8Aug2026, source-date12Dec2025 | Publisher states public domain |
| Latin | SacredBible.org1914 Hetzenauer Clementine Vulgate | Original five Windows-1252 HTML byte versions | Maintainer states online text/site files public domain |
| English | eBible World English Bible updated66-book edition | Acquired ZIP SHA and UTC; package/source22Sep2026 | Text public domain; name/trademark and altered-text labeling limits preserved |

Hebrew documentation distinguishes base text from morphology and warns against NFC normalization. Required attribution is preserved in the rights ledger. We have not normalized or flattened the XML. [Pinned OSHB source](https://github.com/openscriptures/morphhb/tree/3d15126fb1ef74867fc1434be1942e837932691f), [license](https://github.com/openscriptures/morphhb/blob/3d15126fb1ef74867fc1434be1942e837932691f/LICENSE.md).

The Arabic publisher identifies the translation and contributors; its details-page2020 date is not the acquired archive's byte version. [Arabic source](https://ebible.org/details.php?id=arb-vd). The English page retains2020 stable-edition wording while the package records a2026 source/generation date; we preserve both statements and pin bytes rather than claim an unchanged2020 text. [English source](https://ebible.org/details.php?id=engwebp). The Latin edition identifies its1914 printed basis and reuse terms. [Latin version statement](https://www.sacredbible.org/vulgate1914/version.htm).

## Inventory and sample findings

Exactly Genesis, Exodus, Leviticus, Numbers and Deuteronomy were scoped for each language. Each has187 chapter identifiers across those five books. Verse identifiers total5,853 Hebrew;5,852 Arabic;5,846 Latin;5,852 English. Differences are retained and not repaired into assumed verse alignment. Book/chapter grouping is an editorial structure, not independent physical manuscript evidence.

The forty fixed raw samples are Genesis1:1-5 and Exodus1:1-5 in each language. All were inspected. Samples with source offsets, complete twenty-book inventory.

- Hebrew samples preserve pointing, cantillation, final letters, maqaf, paragraph/punctuation segments and slash-marked morphology. Exodus1:3 includes an English editorial note. OSIS note/rdg/catchWord content must remain separate from the selected base reading. Genesis31:47 contains two words explicitly marked ANp in the source, so Hebrew-script text is not automatically monolingual Hebrew.
- English Genesis1:1 contains a Hebrew-script gloss inside a footnote. Strong-number attributes and word wrappers are metadata. An apostrophe can sit outside a word wrapper, as in Jacob's; inserting spaces around every markup boundary would create false tokens.
- Arabic samples retain vocalization, wasla and punctuation. Dropping combining marks does not automatically specify how distinct letter codepoints are treated.
- Latin samples retain ligatures, capitalization, punctuation and original Windows-1252 encoding. Any ligature expansion or u/v/i/j policy will be a named later transformation.

These are parser requirements, not measured language fingerprints. We did not count a native-to-language distance, normalize by a favored outcome or use the original paper's unavailable inputs.

## Preservation and verification

20 remote payloads total12,836,344bytes, within24-asset/20MB-per-asset/60MB-total caps. Arabic and English archives have140 members and26,939,016 total expanded bytes; all members were safety/hash/CRC checked, and only13 scoped book/rights/front-matter members were extracted. Original archives remain intact. No remote code was executed.

The independent verifier reconstructs17 Hebrew Git tree objects and verifies7 raw blobs against the pinned commit tree. It verifies all payload hashes, archive members/extracted bytes,20 book inventories,40 sample offsets and18 documentary anchors, plus readiness arithmetic. All1,663 prior hashes remain intact. [Validation](../results/E053/v1/validation.json), acquisition manifest. Rights and linguistic judgments remain documentary interpretations, not independently proven scientific conclusions.

Preserved minor issues: the web viewer does not open ZIP payloads, while ordinary verified-TLS retrieval succeeded; default Windows console decoding/printing failed on multilingual text and was corrected explicitly; two anchor searches crossed a README line break and were replaced by a contiguous literal. No source content, protocol gate, TLS policy or outcome was changed to recover these checks.

## Limits and next step

This is a related-genre modern-edition control set, not a historical handwritten reference set. Five books per language do not supply broad genre/language coverage. Translation relationships, repeated formulae, orthographic choices, quoted words and edition differences may affect fingerprints. E038 manuscript-final-form gates remain unmet and are not superseded here.

[E054 design](../experiments/E054_design_brief.md) freezes source-specific extraction with adversarial markup fixtures, retained editorial exclusions and clean verse provenance. A later normalization/benchmark stage must separate books across fitting/evaluation, equalize budgets, include wrong-language and absent-language controls, and avoid interpreting a mandatory nearest match as proof. No GPU, Azure, publication, researcher contact or active job.
