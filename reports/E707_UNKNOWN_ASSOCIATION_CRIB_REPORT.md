# E707 — Keeping uncertain word-to-label associations in the calculation

## Result

The exact literal-key solver passes 16 correctness fixtures and all 512 finite base questions plus 512 paired questions with placement restrictions removed. An independent implementation enumerates every injective full key, decodes the rows and lists matching substrings/assignment combinations. All partial maps and every form/location witness agree. All 512 full-key-set monotonicity checks pass.

The random finite cases have 248 compatible base questions and 301 compatible relaxed questions; the remaining 264/211 are complete empty sets. Removing location restrictions strictly increases the compatible full-key set in 135 pairs. These are feasibility counts on artificial symbols and words, not reading accuracy, statistical significance, plant-identification success or a false-decipherment rate.

The engine returns 533 base and 826 relaxed partial-map records across questions. Those records are disjunctions and can have overlapping full-key completions. Their totals are not distinct full-key counts. The independent audit separately retains 2,414 compatible full-key instances across the 1,024 questions and 2,986 placement-assignment instances; repeated questions and instances are dependent. No arbitrary values are assigned to uncovered units.

## Diagnostic examples

|Fixed example|Observation|Implication|
|---|---|---|
|Same-pattern alternatives|Both ABAB and CDCD fit opaque xyxy with different partial maps.|Repeated-letter shape alone cannot establish a word's meaning.|
|Unknown label rows|Two row assignments/key restrictions fit; supporting one row leaves one restriction.|Object-to-label association carries information and must be supplied or preserved as uncertain.|
|Shared-key conflict|Two individually compatible fixed clues have no common key.|Local fits cannot be combined without a global consistency check.|
|Duplicate spelling|One partial map has two form-index witnesses.|Duplicate source alternatives retain provenance without becoming two keys.|
|Uncovered units|One partial map has two full observed-key completions.|A unique partial restriction need not identify the rest of the key.|
|Node limits|Three intentional caps preserve the pending frontier; one has already found a map.|A found map in an unfinished search cannot certify uniqueness or completeness.|

The independent censor audit checks every complete assignment is represented by a found leaf or pending prefix and reconstructs all saved prefix maps. The random grid has no accidental censor or unrun question. The original code, generator, oracle, tests and outputs were frozen at their declared stages. Generated producer artifacts total 1,520,571 bytes; the producer body took about 0.14 seconds locally. Timing is descriptive, not a benchmark. Storage guards clean.

## Scope and significance

The advance over the supplied row/word interventions is explicit retention of unknown row/offset associations and alternate spellings under one shared key. It qualifies one component of a possible future semantic-clue workflow. It does not supply the clues. A substring match does not assert a complete word, caption role, object binding or botanical identity.

The family is a supplied one-unit-to-one-character injective substitution with a known finite alphabet. It has no NULL/COPY, variable-length glyphs, unknown language, dictionary or language score. Historical Voynich may not satisfy these assumptions. All inputs are source-free; no new native, protected or image data are used. Original E650/E480/E663 outcomes and closed grids remain unchanged.

Next consider a separately registered known-source control with constructed label rows: freeze the word identities and codebooks before inference, compare supplied versus unknown associations, retain a coherent wrong-word control, and assess only conservative predictions from all completed partial maps. Such a test would still be oracle word information in an artificial cipher, not a botanical decipherment. Do not start a larger run near the allowance cutoff.

## Plain-language explanation

**Question.** If we think a picture's name is known but are unsure which writing belongs to it, can we keep that uncertainty instead of choosing a convenient label?

**Approach.** We tested small artificial examples where every possible key and label location can be checked. All suggested words must obey the same key.

**Findings.** The software keeps every compatible location and spelling. Two clues can fit separately yet conflict together. A wrong word with the right repeated-letter pattern can still fit. One remaining partial key can also leave other letters undecided.

**Limitations.** These are controlled symbol examples. We have not established a real plant name, caption relationship, language or Voynich letter.

**Next step.** Test the same uncertainty handling on constructed labels from known text before considering any independently supported manuscript clue.
