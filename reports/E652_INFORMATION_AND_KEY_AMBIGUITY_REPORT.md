# E652: correct word clues improve fitting, but a valid fit can remain ambiguous

## Plain-language explanation

**Question.** Why did a few valid keys from the word-clue test fail to reproduce
all the words used to construct the examples? Would perfectly reading the
written signs resolve the difference, or would we need more information about
the words themselves?

**Approach.** Keep the saved answers fixed. Compare the known original key with
one complete extension of each returned partial key. Try exact original signs,
all intended word identities, or both. This is direct checking of supplied keys;
we do not run the decoder again or search for a better answer.

**Findings.** Five saved query results, from just two constructed examples,
admit a second complete key that differs on an actually used plaintext unit.
Both keys still fit when the exact original ciphertext is supplied. Supplying
all intended word identities rejects those specific alternate full keys.
The five results reuse two underlying key pairs; they are not five independent
discoveries. Some differences involve an unassigned unit filled during completion.

**Significance.** For these examples, improving sign reading alone cannot select
one key within the declared model. More computation cannot make two valid keys
unique. Further word/context evidence can reject the particular alternatives
we checked, so future work needs meaningful new predictions as well as better
image reading. No actual Voynich word has been identified.

**Limitations.** A returned partial key is not always an explicitly wrong full
alphabet. Two queries already assign an observed unit differently; three leave
the differing observed unit unassigned and our chosen full extension fills it.
We do not claim every extension of those partial keys is wrong. Rejecting one
alternate full key does not establish that the original is unique. These are
known constructions with a supplied dictionary, not manuscript translations.

**Next step.** Preserve the E650 improvement (8 fits without clues,20 with four)
and its stricter original-key agreement (8 versus18) separately. Build fresh
known-source predictions using words/context not used for fitting, plus explicit
source-coverage controls. The medical development index can support a separately
declared source view; it is not an independent test or a semantic anchor itself.
Keep all failed native/optical gates and represent physical uncertainty explicitly.

## Literal two-key certificates

All 67 E650 positive first witnesses are included:8/19/20/20 across A0–A3.
536 supplied-full-key/condition evaluations cover both keys in four conditions.
The planted key fits every one. No new candidate key is searched. A fixed-key
incompatibility never becomes a parent-family or language exclusion.

|Information condition|Planted keys fitting|Saved full extensions fitting|Queries proving two observed keys|Distinct observed-key pairs|
|---|---:|---:|---:|---:|
|EXISTING|67|67|5|2|
|ALL_WORD_IDENTITIES|67|62|0|0|
|TRUE_RAWS_ONLY|67|67|5|2|
|BOTH|67|62|0|0|

EXISTING preserves each arm's hints and all raw alternatives. ALL_WORD_IDENTITIES
adds the42true word IDs without fixing which spelling alternative is actual.
TRUE_RAWS_ONLY gives only the original ciphertext, preserving the arm's original
hints. BOTH supplies both oracles. This is an information diagnostic, not a
claim that all word identities or perfect readings are available for Voynich.

The two distinct pairs occur in L0018 and L0030. Their source view is HE_FINAL;
that is metadata of a constructed known example, not evidence for Hebrew in the
manuscript. L0018's generator uses PREFIX_MARKER_UD/k4; L0030 uses
CONCAT_SINGLETONS_NONUD/k8. Ordinary returned keys have no promised UD property.
Formal codewords and codepoint spellings remain separate from historical glyphs.

|Saved query|Already assigned differing observed units|Differing observed units filled by padding|Groups rejecting this full key when their intended words are supplied|
|---|---|---|---|
|L0018_A2|[10]|[15]|[16, 18, 25, 40]|
|L0018_A3|[10]|[15]|[16, 18, 25, 40]|
|L0030_A1|[]|[10]|[18, 25]|
|L0030_A2|[]|[10]|[18, 25]|
|L0030_A3|[]|[10]|[18, 25]|

All group indices are zero-based. The records preserve complete original unit
inventories/alphabet, key rows, original versus extended equation agreement,
every candidate(raw-index,word-index) pair and proof digests. Difference only
on a unit absent from the generating words does not count as observed-key
ambiguity. A difference on a generating unit left unassigned by the returned
partial key is labeled explicitly; this is one full extension, not recovered
letters or an exclusion of its entire completion cylinder.

Original exact-first-witness agreement remains E650's38/40of42for these saved
queries. It is not revised after padding. Supplied full keys are injective in
the original one/two-symbol domain; all hints and raw constraints are checked by
literal forward word equations. Two distinct compatible supplied keys are a
sufficient nonuniqueness certificate; exhaustive family enumeration is unnecessary.

## Word choices with a key already supplied

Under EXISTING, the planted full key has more than one eligible word ID in at
least one group in11of67queries; saved full extensions do in15of67. These are
dependent per-query counts, influenced by hints and retained raw alternatives,
not source-language probabilities. The full per-condition word/raw breakdown
is retained in the descriptive summary. Word identity, raw choice, codeword
parsing and key uniqueness are distinct questions. Ordinary feasibility does
not settle them together.

## Verification and preservation

Ten fixtures and15,360finite fixed-key questions qualify the reader against
independent direct equations and 195,840 complete word-pair
products. No key-search algorithm is introduced. Full trace outputs freeze
before independent verification of every key, padding, equation, reading set,
observed-unit difference, duplicate pair and summary count. Source inputs are
exactly bound to E650/E644; nothing is refitted or selected for a preferred result.

Producer5.21s; independent trace audit58.14s. All four
monitored stages finish cleanly with no physical disk events. All failed,
unfinished and earlier positive results remain. No native/protected/image
exposure, new fitting dictionary, GPU/Azure, publication/contact or reset.

[Protocol](../experiments/E652_FIXED_KEY_INFORMATION_AMBIGUITY_PROTOCOL.md),
independent audit,
descriptive ambiguity.
