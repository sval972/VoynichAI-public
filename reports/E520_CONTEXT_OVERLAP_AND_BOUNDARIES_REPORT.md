# E520 — Exact overlap is limited; provenance and representation remain uncertain

The fixed external scoring view contains 517 whole segments and 2,574 word occurrences. It joins their accepted Devanagari FORM words with one ASCII space, explicitly differing from literal source spacing where applicable. Each original and literal converted context remains alongside this new derived view. The 40 words in the five wholly refused contexts are not rescued; no cross-block joining occurs.

The legacy Sanskrit TRAIN view contains 52 source-line scoring segments and 714 words. All 718 original token positions reconcile exactly; four literal `[missing?]` lines retain their uncertainty dispositions and do not enter scores. Every candidate will use the same original index spans. Punctuation intent and orthographic parity are still unestablished.

There are 24 distinct exact shared one-word windows between the external and legacy views, zero shared three-word windows and zero shared five-word windows. All occurrence positions are retained. One external word sequence is duplicated, within the same conservatively assigned role group; no cross-group exact duplicate sequence was found. Exact mismatch is not proof of independent authorship, translation, edition, or absence of normalized/fuzzy overlap. Short common words are not automatically leakage. The seven source files represent six coupled groups, not 517 independent documents.

Six fixtures pass. An independent window-ending occurrence index reproduces all width-1/3/5 matches, full positions, duplicate sequences and source-index reconciliation. Both storage guards are clean. No model, ranking, protected text or native script interpretation was added.

Next qualify a small probability model on synthetic examples before fitting this pilot. Use length and unigram baselines, explicit unseen-character handling, fixed context lengths and an oracle-known-key stress test. Any result on the legacy source must retain the representation and domain caveats; a ranking is not a decipherment.

## Plain-language explanation

**Question.** Would the model's training text simply contain the passage we later ask it to judge, and where should the judgments stop?

**Approach.** We looked for exact matching word sequences and fixed sentence boundaries before training. Missing passages remain breaks.

**Findings.** The two sources share some words, but no exact sequences of three or five words in these views. One external sentence repeats inside one source group.

**Limitations.** Different spellings can hide overlap. These checks do not establish independent sources or matching punctuation conventions.

**Next step.** Verify the probability calculations, then test whether context adds useful information beyond word length and common characters.
