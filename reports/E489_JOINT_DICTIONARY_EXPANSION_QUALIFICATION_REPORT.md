# E489 — Joint dictionary/string-expansion inference passes finite qualification

The new solver infers an injective unit-to-nonempty-string key from a shared dictionary, without supplied word-by-word plaintext. It first enumerates local word/key relations, then joins them under one consistent global key. This is a different model from the earlier one-unit/one-codepoint fit and from E475supplied word cribs. It does not model arbitrary reordering, contextual sound changes, homophones or all writing systems.

P1all six complete finite binary-alphabet cases agree with independent exhaustive full-codebook enumeration; all complete local relations agree too. Thirteen cases: nine complete/four censored,22returnedkeys. Independent480full and582localcodebookchecks pass; eleven scientific fixtures pass. P2all four cap controls remain CENSORED/no certified uniqueness, including localnode, jointcheck, row and totalnode caps. Searching only an incomplete relation cannot prove absence.

The correct compound toy dictionary gives one key0→ab,1→a; a deliberately wrong dictionary also gives a unique different key0→ba,1→b. An empty dictionary gives complete zero. This is expected: model uniqueness depends on the assumed vocabulary, not historical truth. The result is a source-free algorithm qualification, not a decipherment, language test, false-positive rate or evidence for an actual Voynich key.

Outputs frozen before independent audit. E475cribsolver reused by production; auditor separately enumerates all injective keys over six finite strings and decodes literal words directly. Shared Pythonstring/equality operations; independent algorithmic enumeration. Guardedproducer2.91seconds/audit3.00seconds, no physicalstorageevents. No natural/native/protected text, images, cloud/modeltraining or witness changes. Next known-natural encodedTRAINcontrols using fixed full source vocabularies, with missing-answer and wrong-vocabulary arms, coverage and censoring recorded before any native use.

## Plain-language explanation

**Question.** Can we search for a consistent key when one written unit may stand for several letters and we do not know each word's meaning?

**Approach.** We built a search that requires every test word to belong to one fixed dictionary under the same key. Small test cases let us check every possible answer independently.

**Findings.** The search returns the correct complete answer sets and labels unfinished searches as unfinished. It can recover a small compound key, but a wrong dictionary can also produce a unique answer.

**Limitations.** These are artificial examples. A neat dictionary fit alone would not identify Voynich's language or translation.

**Next step.** Test the method on known encoded natural text and inspect missing-answer, ambiguity and prediction behavior before applying it to the manuscript.
