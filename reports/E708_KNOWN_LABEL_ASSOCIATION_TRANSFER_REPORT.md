# E708 — Correct clue transfer and a coherent wrong-clue counterexample

## Question and result

Can uncertain word-to-label associations be retained while making conservative predictions on later text? All 24 registered constructed-source queries complete, with no search cap or unrun query. Every query has one compatible partial map. All 12 true-word conditions retain a teacher-compatible restriction; all 12 shifted-word conditions retain the deliberately constructed rotated-key restriction. No condition reads a complete later stream.

The same two later passages contain 214 letter positions in 48 source WORD occurrences. The table pools those two passages within each condition, without pooling the dependent clue-count or association variants.

|Supplied clue words|True-word correct / wrong / abstained|Coherently shifted-word correct / wrong / abstained|
|---:|---:|---:|
|1|70 / 0 / 144|0 / 70 / 144|
|2|120 / 0 / 94|0 / 120 / 94|
|4|148 / 0 / 66|0 / 148 / 66|

Both ORACLE_ROW_START and UNKNOWN_ROW_OFFSET give these same forecasts and partial-map sets in this small construction. The first clue's equality pattern already distinguishes its compatible mapping within the four supplied rows. This does not establish general location invariance or solve real picture-to-caption association. Alternative placements are retained rather than selected using source answers.

## Why the wrong-clue arm matters

Every letter of each supplied word is rotated once through the frozen alphabet in the shifted arm. This preserves equality patterns and makes all clues coherent under an alternative key. Those strings are artificial wrong clues; they are not proposed Arabic plant names, natural spelling mistakes or a sample of plausible alternative identifications.

Consequently, equal structural fit and equal later-text coverage are expected under this construction. The wrong key makes every emitted later letter wrong. This is a controlled counterexample, not a surprising empirical error rate or a new cryptanalytic theorem. It demonstrates why a unique conditional fit and its ability to extend to further text cannot validate guessed word meanings. The later text has known truth here, so the mistake is detectable; Voynich does not supply that answer key.

One partial map is not a complete observed key. Missing units remain unfilled, and this experiment does not count arbitrary completions as recovered letters. Forecasts emit only assignments explicitly shared by every compatible partial map. Even an uncovered unit with just one unused alphabet value is withheld under this policy.

## Design and qualification

The unchanged medical DEVELOPMENT source supplies the first four distinct words of length at least four in each fixed 100-word selection window at offsets 280000 and 300000. The following 24 words at each offset+100 supply prediction targets. The first 100 words are a selection window, not model training. All 248 inspected source records and raw byte origins are retained. The selected eight words are constructed labels; no historical botanical headings or illustrations are identified.

The supplied 36-character alphabet, two literal substitution books and row-order permutations were frozen before selected source values. The solver receives opaque label rows, intended clue strings and probe units. The teacher book and later plaintext labels are not parsed by inference; raw-byte integrity checks remain explicitly distinct from semantic truth access. Complete predictions freeze before evaluation. This is a prospective registered intervention on an already exposed source work, not fresh blind evaluation or a double-blind observer test.

The new forecast component passes 16 fixtures and all 512 finite cases against explicit full-injective-key enumeration, covering 1,875 distinct full-key instances. Fifteen conditional single-remainder position instances remain un-emitted. The independent placement oracle also matches full-key enumeration on all 1,024 earlier E707 finite questions before source preparation.

The actual audit independently reconstructs both random books/row orders, all 248 raw-source records, first-eligible word selection, intended clue transformations/locations, every compatible placement combination and partial map, and every predicted/withheld character. It checks 144 placement combinations and 45,128 candidate-value feasibility tests, reproduces all reported metrics and all 1,892 error/abstention condition-instance rows with raw byte origins. Twelve matched association pairs have identical partial-map sets. Repeated source positions across conditions are not independent replications.

All searches finish locally in seconds, and compressed predictions total 36,230 bytes. No GPU, Azure, network, new image, native/protected text, training, publication, contact or reset is used. All storage guards are clean. The fixed control is CLOSED without a word, clue-count, alphabet, row or model rescue.

## Interpretation and next decision

The qualified capability is conservative transfer from assumed known word identities when location may be unknown, within a supplied literal alphabet/family. The unresolved scientific requirement is independent evidence that any real proposed identity and its text/object relation are correct. Arabic remains a known control language, not an identified Voynich language. Native glyph identity and the actual encoding family remain open.

Further variants of this same literal control are unlikely to remove that evidence gap. The [research decision note](E708_RESEARCH_DECISION_NOTE.md) prioritizes an independently checkable manuscript evidence question and keeps all closed grids intact. Do not treat the blocked known-herbal delivery route as a failure of the whole project or as a reason to guess missing captions.

## Plain-language explanation

**Question.** If a few word clues are right, can they help read later text even when their label locations are uncertain?

**Approach.** I turned known text into artificial label rows, supplied a few word clues and asked the solver to keep all possible links. I then tried the resulting partial key on later words. A second arm deliberately supplied a consistent set of wrong clues.

**Findings.** Four correct clues read 148 of 214 later letters correctly, leaving 66 unknown. Wrong but consistently transformed clues fit equally well and read the same number of positions, all incorrectly. In these small examples the unknown label locations caused no additional ambiguity.

**Limitations.** We supplied the language, alphabet, type of cipher, word clues and constructed label boundaries. The false clues were designed to be consistent. This does not identify a Voynich plant, word or key.

**Next step.** Seek independent evidence for an actual proposed word and its connection to the writing, rather than extending the same artificial controls.
