# E085 — Non-biblical text sources: readiness and limits

Completed2026-09-27. Documentary preparation for known-answer controls. No decoder experiment, language ranking or new Voynich exposure.

## Plain-language explanation

Our earlier decoding tests used biblical texts. A method can look successful on that familiar vocabulary and still struggle with another kind of writing. We therefore checked independent legal, medical, natural-history and herbal sources whose actual texts and languages are known.

Two substantial sources are ready for careful extraction: Pliny's Latin Natural History and an English edition of Culpeper's herbal. The selected Hebrew export is readable but contains only44 introductory paragraphs, not the whole legal work. The Arabic medical text is large, but its conversion loses named section headings, leaving a structural question unresolved.

These sources bring useful new vocabulary and different prose, but they also contain traps. Pliny's file includes tens of thousands of scholarly notes; Culpeper's edition includes later additions and documented spelling corrections. Feeding those files straight into a model would mix different kinds of text. The next step will preserve the original files while creating traceable records that keep those layers separate. Nothing here identifies Voynich's language or confirms a plant in its illustrations.

## Registered selection and decisions

[Protocol](../experiments/E085_text_family_readiness_protocol_v1.md), [registration](../data/metadata/E085_preregistration.json), readiness ledger. Candidate order remained Hebrew/Sefaria, Arabic/OpenITI, Latin/Perseus, English/Gutenberg. No author/work/repository was replaced after failure. Selection was based on documented identity, version, rights and structure, never decoder scores.

| Exact scoped source | T1 identity | T2 structure/layers | T3 local text terms | T4 samples | T5 structural units | Decision |
|---|---|---|---|---|---|---|
| Mechon Mamre Mishneh Torah, Sefaria export |Pass|Pass|Pass|Pass|Pass:44 paragraphs|Small scoped extraction only|
| OpenITI ALCorpus00024 Arabic Canon |Pass|Unknown|Pass|Pass|Pass:paragraph markers|Defer structured experiment|
| Perseus Pliny `perseus-lat2` |Pass|Pass|Pass|Pass|Pass:37 books|Extract with apparatus retained separately|
| Gutenberg49513 Culpeper |Pass|Pass|Pass|Pass|Pass:named headings|Extract with editorial layers retained separately|

T5 is a minimal preparation gate, not a claim of independent books or adequate statistical power. Hebrew paragraph units do not create44 independent works. No token budget has yet been established; extraction readiness is not benchmark readiness. These distinct works and periods cannot by themselves support a controlled language ranking.

## Source evidence and parser requirements

### Hebrew

The [Sefaria export repository](https://github.com/Sefaria/Sefaria-Export/tree/a44f49f77124d113707d17608dc175e1c92003d9) now provides a small index and public storage links. Its main index exceeds our20MB payload cap, so it was not downloaded. Bounded bucket-prefix listings instead identify712 noncommentary objects across the introduction and14 book categories. The exact chosen version label occurs in only one file: Transmission of the Oral Law. We did not merge similarly named Mechon Mamre variants or substitute Wikisource files.

[Primary Sefaria version metadata](https://www.sefaria.org/Mishneh_Torah%2C_Transmission_of_the_Oral_Law.6?lang=he&with=About) identifies the medieval Maimonidean legal work and labels this Hebrew version Public Domain. The acquired JSON repeats that label and exposes44 indexed paragraphs. Its first two preserve pointing, punctuation and biblical quotations. This is an edited text control, not a historical glyph transcription or a wholly unrelated vocabulary source.

A selection error was caught before any sample-body acquisition: the first saved choice incorrectly omitted the documented Mechon Mamre version and selected Wikisource. The corrected choice follows the frozen lexicographic rule. Both records remain; the original was not overwritten. The About/search page had already exposed some introductory wording, so that exposure is documented. The limited chosen export cannot be expanded by silently joining other versions.

### Arabic

The pinned [OpenITI version](https://github.com/OpenITI/0450AH/blob/8b80029191e1b7a8809d812ec6186df862e18217/data/0428IbnSina/0428IbnSina.QanunFiTibb/0428IbnSina.QanunFiTibb.ALCorpus00024-ara1) is the first eligible identifier in the saved four-version inventory. Its header describes the New Delhi1981–89 five-volume edition and credits transcription by Samer Alsaj. The [linked primary corpus page](https://www.arabic-latin-corpus.philosophie.uni-wuerzburg.de/text/Avic_Canon_ar.index.xhtml) gives the printed basis but is now version0.4.0, with additional transcriber credits. Our acquired conversion declares0.2.0; it is not silently treated as the current primary text.

[OpenITI documentation](https://openiti.org/documentation/) supplies the corpus CC-BY-NC-SA4.0 reuse policy and explains conversion/annotation conventions. The preserved file has5,922 paragraph markers and no mARkdown named-heading markers. Its opening prose describes five books, but a dependable mapping of that hierarchy and editorial material into the converted file is not established. Angle/square brackets and quoted additions require explicit handling. T2 remains unknown; this source is not fed into grouped experiments now.

The other versions' metadata stay separate. In particular, the Shamela annotation reports incomplete sentences, pagination problems and missing passages; those warnings also mention JK. We do not attribute those defects to ALCorpus without evidence, and do not replace the chosen edition with the annotated version to obtain nicer headings.

### Latin

The pinned [Perseus edition](https://github.com/PerseusDL/canonical-latinLit/blob/cc843833e101992ba54549005273cfe61a33504b/data/phi0978/phi001/phi0978.phi001.perseus-lat2.xml) identifies Pliny, Mayhoff's1906 printed basis and its electronic editorial history. It is the available Latin `lat2` edition; older catalogue `lat1` references are not used as proof of byte identity. Repository terms state CC-BY-SA4.0 unless otherwise indicated; no conflicting component label was found in the scoped header.

The XML contains37 books and1,116 chapter divisions. Its body also contains69,141 `note` and5,790 `add` elements, plus foreign-language markup; Latin, Greek and English appear in the header's language inventory. Initial markup fragments from the first two chapters, `1.praef` and `1.2`, show apparatus embedded between word fragments and an ancient contents list. Extraction must not concatenate every text node or insert spaces at every inline tag. Notes, additions, headings, milestones and foreign spans need distinct records and explicit later policies.

### English

[Project Gutenberg49513](https://www.gutenberg.org/ebooks/49513) identifies English, US public-domain status and its proofreading/scan credits. The title page is Thomas Kelly1850; the original epistle is dated1653, and Gutenberg records release2015/update2024. These are different dates and editorial layers, not an untouched seventeenth-century witness. The primary author catalogue lists one work; its web view succeeded, while the raw request returned504 and was preserved.

The HTML has452 level1–3 headings spanning front matter, the herbal, annexed works, indexes and licence. After the main herbal heading, the fixed first two samples are Amara Dulcis and All-heal. Original source spans are saved; no plant identification against Voynich is attempted. The transcriber's notes retain many spelling/hyphenation variants but document selected repairs, inconsistent typography and Latin terms. Those editorial choices remain source metadata; extraction will not erase them or present the text as pure monolingual English.

## Verification and preservation

[Independent validation](../results/E085/v1/validation.json) passed:30 HTTP attempts and25,146,165 body bytes;13 Git blobs and three reconstructed trees; one export MD5 against its public listing; source/response hashes; all452 English headings,5,922 Arabic paragraph positions,37 Latin books/1,116 chapters and44 Hebrew paragraphs; gate arithmetic; eight structural-parser tests; all3,987 prior unique hashes.

The original failed Hebrew choice, an incorrect OpenITI URL returning404, unsupported XHTML in the web reader, the Gutenberg504, UTF-8 console issues and a parser-fixture name collision remain documented in operations. No source bytes or prior experiment were changed. Git commits pin repository sources; the Sefaria storage object and Gutenberg page are independently byte-pinned. No images, models, external code, GPU, Azure, researcher contact or publication.

Documentary and rights judgments are evidence-scoped interpretations, not independent linguistic/paleographic/legal certification. Search snippets contained some known-source wording before the fixed samples; exposure records it. No Voynich validation/test text was used, and no new source was normalized or scored.

## Next step

[E086](../experiments/E086_design_brief.md) will register lossless, source-specific extraction for the ready Latin/English sources and the small Hebrew introduction. Preserve every editorial exclusion and text span, then verify independently before deciding normalized views or budgets. Keep Arabic's named-structure gate open. Freeze source groups and data-exposure rules before any decoder evaluation; do not tune the existing decoder on these audit samples.
