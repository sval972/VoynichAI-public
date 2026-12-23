# L001 support note: word-final forms and the juniper name

2026-09-20. Documentary review only. No Voynich corpus statistics, image classification, model fitting, or experiment was run. This note supports the separate review of the published Hebrew-language and plant-name claims; it does not endorse their decipherments.

## Plain-language explanation

Your observation suggests a useful question: are some Voynich symbols ordinary letters written differently at the end of a word? Hebrew really does use that convention. But Greek and Arabic also have position-dependent letter shapes, and ordinary grammatical endings can produce similar patterns. We need to test the mechanism before choosing a language.

The Hebrew name **ערער** really is an official name for juniper. Arabic also uses **عرعر**, with the same repeated two-letter pattern. That makes the botanical clue worth retaining, but it cannot by itself distinguish those languages. We still need independent evidence that the drawing is juniper, that the nearby text names it, and that one fixed letter mapping correctly predicts additional words. Neither letter in ערער has a special Hebrew final form, so the two clues should be investigated separately.

## What is established by the orthographic sources

The five ordinary/final Hebrew letter pairs are:

| Letter | Ordinary form | Final form | Unicode ordinary / final |
| --- | --- | --- | --- |
| Kaf | כ | ך | U+05DB / U+05DA |
| Mem | מ | ם | U+05DE / U+05DD |
| Nun | נ | ן | U+05E0 / U+05DF |
| Pe | פ | ף | U+05E4 / U+05E3 |
| Tsadi | צ | ץ | U+05E6 / U+05E5 |

The character identities are documented in the [Unicode 16 names list](https://www.unicode.org/Public/16.0.0/ucd/NamesList.txt), Hebrew block. These are paired forms of letters, not five additional grammatical suffixes. The [Unicode 16 Hebrew specification, section 9.1.1](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-9/) describes their generally word-final use and spelling exceptions, especially names, borrowings, and some Yiddish words. It also states that Hebrew script runs right to left and writes multiple languages, including Yiddish and Judezmo. Thus even identification of a Hebrew-script convention would not identify the underlying language.

Historical caution: this modern encoding specification is not a survey of medieval scribal practice. [The transmitted Isaiah 9:6 text and its commentaries](https://www.sefaria.org/Isaiah.9.6?lang=bi&with=Commentary) illustrate why written/read forms and word division require care: the closed mem and the relation between לם רבה and למרבה have a documented interpretive history. We should not impose an exception-free rule on every historical witness, or explain inconvenient Voynich instances away as exceptions after seeing them.

Useful controls:

- **Greek:** ordinary sigma σ and final sigma ς provide a non-Semitic comparison. The [Unicode sigma FAQ](https://unicode.org/faq/casemap_charprop.html) explains the usual word-position convention. This is a control for positional allography, not evidence that Voynich is Greek.
- **Arabic:** contextual shapes depend on adjacent letters' joining behavior; connected letters can have isolated, initial, medial, and final forms. A joining sequence can stop inside a word. This mechanism therefore differs from a simple word-final replacement rule. See [Unicode 16 section 9.2, Arabic shaping](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-9/) and the [Arabic FAQ](https://www.unicode.org/faq/arabic.html). Standard base-character Unicode text does not automatically expose these visible glyph variants as distinct codepoints; a comparison that ignores this would be unfair.
- **Abbreviation and suffix alternatives:** the project's existing E012–E014 historical abbreviation evidence supplies a separately motivated mechanism. A recurrent word-ending sign could abbreviate material or encode a suffix rather than be a positional spelling variant. The present review adds no new quantitative abbreviation claim.

## What the juniper name establishes—and does not

The [Hebrew Academy terminology entry](https://terms.hebrew-academy.org.il/munnah/43639_1/%D7%A2%D6%B7%D7%A8%D6%B0%D7%A2%D6%B8%D7%A8) associates עַרְעָר / ערער with **Juniperus**, citing its 1930 and 1946 botanical lists. This verifies the user's modern lexical observation. It does not date a particular medieval usage. The 1946 entry itself notes a scholarly proposal connecting juniper with the Biblical name ברוש, another reason not to equate a modern plant name with an unambiguous ancient taxon.

For Arabic, [Kew's Medicinal Plant Names Services entry for Juniperus phoenicea](https://mpns.science.kew.org/mpns-portal/plantDetail?dbs=wcs&filter=&fuzzy=false&nameType=all&plantId=377581&query=) lists **عرعر**, referencing medicinal plants in Jordan (Oran, 1998). The [Saudi National Center for Vegetation Cover page](https://www.ncvc.gov.sa/ar/digitalKnowledge/Pages/Forests-and-Valleys.aspx) also uses العرعر with **Juniperus procera**. These support contemporary usage across more than one juniper species; they do not supply an exact species identification for the Voynich drawing.

The original scholarly reassessment by [Dafni and Böck (2019), *Medicinal plants of the Bible—revisited*](https://pmc.ncbi.nlm.nih.gov/articles/PMC6882220/) explicitly treats historical plant identifications as graded. Its Table 2 includes ערער / Juniperus at reliability C (high but not certain in the authors' classification), and its discussion describes competing historical interpretations of ברוש. This supports preserving taxonomic uncertainty; it is not a judgment on the Voynich illustration.

The following are deductions from those sources, not further observed Voynich results:

1. Unpointed ערער is ayin–resh–ayin–resh; عرعر is ayn–ra–ayn–ra. Both have the abstract pattern ABAB. Related or borrowed names must be treated as one potentially shared lexical clue, not multiplied as independent confirmations. The exact history of inheritance versus borrowing is **not established by this review**.
2. Neither ayin nor resh belongs to the five Hebrew final-form pairs. The juniper clue therefore provides no direct test of the final-form hypothesis. The companion article review identifies a specific proposal in [Bax (2014), pp. 18–19 and appendix p. 56](https://stephenbax.net/wp-content/uploads/2014/01/Voynich-a-provisional-partial-decoding-BAX.pdf): EVA r and m are both assigned /r/, with m used in a final/isolated role. Even if that proposal were supported, it would be a general positional-allograph claim; Hebrew resh has no sofit partner. The Bax-page observation is supplied by the companion review; the Hebrew character inventory was independently checked here.
3. ABAB reverses to BABA, the same repetition template after relabeling. The pattern alone cannot select a reading direction.
4. A direct letter-for-letter comparison presumes that Voynich units and word boundaries are correct, that vowel treatment is specified, and that the selected token is a plant name. These assumptions require evidence. A nearby occurrence and a visually plausible plant are a hypothesis-generating association, not a bilingual label.
5. Searching many plants, languages, synonyms, vowel deletions, and nearby tokens can yield an appealing accidental match. The search space and unsuccessful candidates must be recorded.

## Proposed later falsifiable work; nothing run here

**Separate the questions.** Register (a) positional allography, (b) Semitic/Hebrew source-language models, and (c) the particular juniper crib independently. A failure or success of one does not automatically decide the others.

**Verify the observation before interpreting it.** In training material only, distinguish a glyph that is exclusively final from one that is merely frequent there. Preserve witness, spacing, unit, line/paragraph position, scribe, and ambiguous-shape qualifications. Check candidate shapes in images; EVA letters are transcription labels, not established ancient letters. This is a future protocol requirement, not a new claim that any chosen glyph is exclusively final.

**Select pairs independently of the score.** A paleographic inventory made without seeing the language-comparison outcome should propose a small, finite set of ordinary/final pairs. If exploratory frequency data help select pairs, use disjoint training-folio development partitions for evaluation and record all tried pairs. Do not merge whichever pair most improves a Hebrew fit. Do not force exactly five Voynich pairs merely because Hebrew has five.

**Demand more than final-position concentration.** A registered allograph model should account for both members' distributions, specify position-based rendering and exceptions prospectively, and improve prediction on excluded development folios without increasing arbitrary flexibility. Score the original observed strings with the normalization/reconstruction accounted for: entropy automatically falls when symbols are merged and is not proof of a correct alphabet. Compare equal-budget allograph, distinct-symbol/suffix, and abbreviation models, with documented positive controls in Hebrew, Greek, and Arabic representations.

**Test a botanical mapping out of sample.** Independently assess the plant image and plausible alternatives without using a desired reading. Freeze candidate taxon, period-attested names, token location, transcription alternatives, direction, vowel rule, and glyph-to-sound mapping. Require the same mapping to predict additional independently identified labels or words, counting failures; do not repair mappings word by word. Modern dictionary matches alone fail the historical readiness gate. Prior public examples are exposed discovery data, never fresh confirmation cases.

**Keep the main holdouts sealed.** These proposals do not authorize validation/test text computation. Any later final confirmation requires a frozen evaluation and the existing exposure log. Documentary exposure from the associated article review must remain visible.

## Source preservation and remaining limits

Acquisition attempts, raw-byte SHA-256 values, sizes, and URLs are preserved in the local source manifest; full third-party bytes stay in ignored `data/raw/L001_final_forms_sources/`. The fetch script is preserved. Six source snapshots were acquired and their content/title anchors inspected; Kew direct retrieval returned HTTP 403, with the error body preserved separately. Its cited lexical entry was visible in the web tool's indexed text, not a successful local snapshot. The Sefaria and Bax references were consulted through the web/companion review and were not downloaded by this branch.

No dated medieval botanical lexicon or manuscript of Hebrew/Arabic plant names has been acquired here. No Voynich glyph pair has been selected, measured, or assigned a sound. This review supports a controlled hypothesis branch, not a Hebrew-language conclusion.
