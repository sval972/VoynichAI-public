# Hebrew, juniper, and final-letter clues: LR001 review

2026-09-20. Documentary review and research-plan revision. **The targeted Ultra review is complete. Return to High for the next research phase; experiments remain paused until the user's switch-back instruction.** No corpus experiment, model training, decoder run, new plant classification, or main-holdout computation was performed. No decipherment or language identification is claimed.

## Plain-language explanation

All three clues deserve a place in the project. They point to different questions: what language might be underneath the writing, whether a pictured plant provides a readable name, and whether some symbols change their shape at word endings.

The computer study found a Hebrew resemblance under a particular test. A closest match is useful, but the computer must return a closest match even when every candidate is wrong. Its attempted readings did not establish meaningful sentences. The plant proposal supplies a possible starting point, but identifying the drawing and choosing the nearby name are both uncertain. Hebrew really has final letter forms, yet that convention is not unique to Hebrew.

The most useful next step is therefore to investigate the ending symbols without assigning them Hebrew sounds. First we should count every relevant kind of ending, including exceptions, and separate word endings from line endings. Only then should we ask whether two symbols behave like alternate shapes of one letter. Separately, we will preserve the juniper proposal and test any proposed letter values on other names under fixed rules. This gives the clues a fair test while preventing an attractive guess from turning into an assumed answer.

## The articles behind the clues

| Lead | Identified source | Assessment for this project |
| --- | --- | --- |
| Computer identifies Hebrew | Hauer and Kondrak, *Decoding Anagrammed Texts Written in an Unknown Language and Script*, TACL 4:75–86, **2016**; widely publicized in 2018 | A useful language-ranking lead with substantial calibration and reproduction gaps |
| Juniper and repeated letters | Stephen Bax, *A proposed partial decoding of the Voynich script*, author PDF, version 1, **January 2014** | A conditional botanical/lexical anchor, not an accepted reading |
| Earlier juniper discussion | Bax, *The Voynich manuscript—informal observations on some linguistic patterns*, **2012, revised 2013**, uploaded May 2014 | Earlier work explicitly qualified by its author; not independent confirmation |
| Final-letter analogy | User's observation, compared with primary orthographic references | A valuable mechanism hypothesis; the manuscript's exact distribution still requires an audit |

Original links and source-specific assessments: [Hauer–Kondrak](https://aclanthology.org/Q16-1006/), [Bax 2014](https://stephenbax.net/wp-content/uploads/2014/01/Voynich-a-provisional-partial-decoding-BAX.pdf), [Bax's warning about his earlier paper](https://stephenbax.net/?p=985). Detailed notes: [language study](../literature/notes/L001_hauer_kondrak_review.md), [juniper proposal](../literature/notes/L001_bax_juniper_review.md), [orthography and plant names](../literature/notes/L001_final_forms_review.md).

## What the Hebrew study actually establishes

The paper reports **97.1%** language-identification accuracy on a known-answer substitution benchmark across 380 languages. Its order-insensitive repeated-letter classifier scored **85.5%**; that classifier produced the notable Hebrew ranking for Voynich. Neither figure is the probability that Voynich is Hebrew. Hebrew's pattern distance was 0.020, versus 0.048 for the runner-up, Malay written in Arabic script. Other methods ranked languages differently. Its input was 43 VMS-B pages in Currier transcription, not our EVA/STA training views. Attempted readings lacked coherent syntax and semantics; dictionary coverage was also high for some vowel-deleted European-language models. See Table 1 and §§5.1–5.4 of the [original paper](https://aclanthology.org/Q16-1006.pdf).

Our assessment: retain Hebrew as a candidate, but require a decision procedure able to reject every candidate. A ranking among supplied languages cannot by itself identify the correct one. Known-answer tests must include different source genres, scripts, transformations, and deliberately wrong languages. Every candidate must receive the same search budget. Apparent dictionary words are particularly weak evidence when the search can rearrange letters, remove vowels, choose spellings, and select among many meanings.

We pinned and read the [released code](https://github.com/bmhauer/hk-langid/tree/e86ef47f79fef9a68438260436050a37e29d4c45), without executing it. Its README omits experimental input data. The inspected literal-character path does not merge Hebrew final forms, but unpublished upstream preparation is unknown. A new run cannot be called an exact reproduction until inputs and normalization are resolved. A replacement historical corpus would support a separately labeled robustness study.

## The juniper proposal: preserve the complete evidence

Bax's main illustration is **f16r**. The discussed forms include **POROR** on facing f15v, **TOROR** on f16r, and **OROM** at a line ending. Extracting a repeated core therefore requires additional decisions. Bax suggests an r/m relationship and a Semitic plant name, but explicitly cautions against identifying the underlying language as Hebrew or Arabic and permits borrowing. The r/m proposal remains speculative. These are source-reported readings and botanical judgments, not independently verified manuscript observations in this review. See pp14–19, 51–52, and 56 of [Bax 2014](https://stephenbax.net/wp-content/uploads/2014/01/Voynich-a-provisional-partial-decoding-BAX.pdf).

The [Hebrew Academy's terminology record](https://terms.hebrew-academy.org.il/munnah/43639_1/%D7%A2%D6%B7%D7%A8%D6%B0%D7%A2%D6%B8%D7%A8) confirms **ערער** for *Juniperus*, citing twentieth-century lists. Arabic **عرعر** is also documented for juniper in [Kew's plant-name record](https://mpns.science.kew.org/mpns-portal/plantDetail?dbs=wcs&filter=&fuzzy=false&nameType=all&plantId=377581&query=). This supports the repeated-name clue, while leaving period, species, and historical usage unresolved. It does not select Hebrew over Arabic or establish the language of surrounding prose.

Our proposed test requires an image-based botanical assessment that allows other taxa and abstention, performed without seeing a desired reading. The lexical side needs dated names, complete observed tokens, fixed segmentation, and one consistent mapping. The same choices must predict additional examples, with unsuccessful candidates retained. Asking whether a drawing could be juniper after choosing ARAR is weaker than predicting juniper independently. Existing Bax examples are discovery material; repeating them cannot count as new confirmation.

## Final forms: the strongest immediate methodological lead

Hebrew's five ordinary/final pairs are **כ/ך, מ/ם, נ/ן, פ/ף, צ/ץ**. They represent positional forms, with exceptions to simple modern word-final rules. Neither **ע** nor **ר** in ערער has such a partner. In particular, Hebrew has no final-resh letter corresponding to Bax's proposed r/m pair. This does not rule out Hebrew under a more complex encoding; it means the juniper reading supplies no direct example of the Hebrew final-letter convention. [Unicode 16 Hebrew specification and character inventory](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-9/).

Other comparisons matter: Greek sigma has ordinary/final forms, and Arabic shapes depend on neighboring joining behavior, which can create a final shape inside a written word. Hebrew script also writes languages other than Hebrew. These are reasons to distinguish **writing convention** from **language identity**. Modern Unicode behavior provides a technical control, not proof of medieval scribal practice. [Unicode sigma guidance](https://unicode.org/faq/casemap_charprop.html), [Arabic joining specification](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-9/).

For Voynich, an end-heavy sign might be an alternate letter shape, suffix, abbreviation, boundary marker, transcription convention, or a feature of a generative process. Distribution alone cannot decide among these. A frequent line-ending form is not automatically a word-final form; a rare sign with no observed interior examples is not automatically prohibited there. We will report opportunities, support, and exceptions before making either claim. No five-pair Voynich inventory will be imposed to resemble Hebrew.

## How the clues interact

These are our analytical deductions, not new manuscript measurements:

1. **Do not multiply dependent clues.** The plant proposal and the language classifier both use repeated-letter information. Hebrew and Arabic forms of a shared plant name also do not create two independent anchors. The exact historical relationship between those names remains unestablished here.
2. **Repetition is not direction.** ABAB reversed is BABA, with the same equality template after relabeling. Word-pattern counts likewise cannot determine reading direction. Any decoder must specify character and word order explicitly.
3. **Separate scrambling models.** Under a bijection and fixed units, an exact ABAB word cannot be perfectly sorted by one global alphabet order: it would become AABB or BBAA. This constrains an exact-sorting model. It does **not** refute arbitrary within-word anagrams, which are allowed by Hauer–Kondrak's general decoder. A longer token containing a securely read OROR subsequence also violates exact sorting; adding P or T does not repair the order. Applying this deduction to Bax's examples still requires secure readings, unit identities, and word boundaries, none independently verified here. No new corpus test of sorting was made.
4. **Specify transformation order.** Final forms realized before scrambling may move into a word's interior; forms realized afterward obey a different model. Folding those forms before analysis discards that evidence. A combined Hebrew/allography/anagram account must choose its order of operations before testing.
5. **Merging signs is not evidence by itself.** A smaller symbol inventory mechanically changes entropy and may make many texts easier to model. Any eventual allography model must assign normalized probabilities to the same original observable strings, account for the cost of choosing a variant, and compete with similarly flexible alternatives.

## Changes to the research plan

The [revised plan and E030 design brief](../experiments/E030_design_brief.md) adds three explicit hypotheses to the [registry](../HYPOTHESES.md): **H009 positional allography**, **H010 a Semitic juniper anchor**, and **H011 Hebrew under specified encodings**. All remain untested. No sound assignment or plant identity is promoted to fact.

After the user returns to High, prioritize a small, preregistered **E030 positional-support audit**. It will inventory word/line/paragraph roles across the fixed training-only representations, retain rare/unknown cases, and report all categories. It will neither merge symbols nor optimize a Hebrew decoder. A subsequent model comparison is conditional on usable support and independently justified candidate pairs. Modern orthographic controls can check measurement code; historical claims require historical witnesses and provenance.

The existing **E029 generator lineage brief is preserved byte-for-byte and deferred**, not discarded. Its narrow causal question remains useful, but the user's clues justify investigating representation first. No E001–E028 result is revised. Existing models remain structural baselines, and E027's generator mismatch remains bounded to its tested implementation.

Botanical anchor preparation and a controlled language-ranking replication are later, conditional branches. They require additional source readiness; neither becomes a broad search for appealing translations. Main validation/test text remains unused computationally. Reused training folds provide development evidence, not independent final confirmation.

## Publication value and unresolved work

This review is a strategy improvement, not a decipherment breakthrough or a new paper result. A possible methods contribution would be a demonstrated failure or robustness of language identification under controlled final-form, unit, and spacing choices. Another would be a validated positional-form mechanism making successful independent predictions. Either requires new experiments, historical source support, comparison with prior work, and a novelty audit.

Unresolved: true glyph units; exclusive versus preferred ending distributions; independent botanical identification; medieval name attestations; exact language-study inputs; appropriate historical comparators; and a source of independent semantic confirmation. Bowern and Lindemann's review already raises relevant methodological concerns, so these criticisms alone are not novel. See the [version-aware assessment](../literature/notes/LR001_methodological_context.md).

## Preservation and access limits

Source hashes, versions, and acquisition outcomes are recorded in the bibliography and documentary evidence registry. The public-exposure log discloses examples encountered in papers, including reserved folios and unidentified published samples. Public examples are not computationally untouched historical evidence; the main split is unchanged.

The Hauer PDF and released code were locally preserved; the Bowern–Lindemann author preprint was preserved and a relevant rendered page inspected. Bax PDFs were readable through the web service, but direct downloads returned HTTP403 and screenshot attempts yielded no viewable image payload. The retained Bax text rendering is labeled as a derivative, not original PDF bytes. We make no independent visual or botanical confirmation from it. Kew's direct-access failure is likewise recorded separately from its web-readable content.

All artifacts remain in VoynichAI. No GPU, Azure resource, long-running job, publication, or researcher contact was needed. **This documentary checkpoint ends here; experiment execution waits for the user's return to High.**

## Documentary verification

Independent source-focused reviews checked the synthesis and next-step design. The exact-sorting discussion was clarified: a securely read alternating subsequence remains incompatible with perfect global sorting even when prefixed. The final audit passes **326 prior artifact hash checks**, **362 total hash checks**, **16 original Git-blob identities**, and the reviewed local links. These establish preservation and documentary consistency, not the truth of proposed readings. See validation record and artifact seal. No scientific experiment ran during these checks.
