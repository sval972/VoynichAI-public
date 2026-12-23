_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E494 — More known words alone do not make the search ready

All718word occurrences of the first fixed known source are supplied as constraints, with219opaque BASE_MARKunit types. Three dictionaries: full source473words, first actual word removed472, next-sourceNepali399. The model remains injective nonempty literal unit expansions of at most16codepoints. The actual full key is valid and fits every word in the full-source arm.

All three cases hit250,000word checks and remain CENSORED, with zero returned keys. Source-arm nodes898,390; removed-answer898,503; next-source558,353. No result excludes the actual key, a language or a script. P1 independent recursive-versus-explicit-stack implementation replay agrees exactly:2,355,246nodes/750,000word checks, no keys. P2 no complete full-source case supports recovery; P3 actual key cannot fit the removed-answer dictionary by construction. Increasing evidence alone has not demonstrated a usable search at these limits.


Producerbody603.62seconds/guard605.06; auditguard595.26seconds. The protocol checks its600second deadline between bounded arms; producer finishes about3.62seconds beyond that target in its last bounded arm, retained rather than hidden as a strict wall-clock cutoff. User notified before producer and again before sustained audit. All storage monitoring clean. No native/protected exposure, image/model/source/tokenization change or Azure resources.

The later separateE495/E496gate work supplies a justified next intervention: reject impossible partially assigned keys using all word constraints before extending them. It does not alterE494's algorithm, evidence or limits. Next qualify that integrated forward search independently and retest these exact input sets. Full-source words are already-exposed modernTRAIN, not historical/Voynich meanings or fresh validation.

## Plain-language explanation

**Question.** Will using the whole known text, rather than six words, let the search find its real key?

**Approach.** We used all718words and kept the encoding model and three dictionary-control types fixed.

**Findings.** Every case reached its search limit without finding a key. This includes the case where the real key definitely exists. The independent audit agrees.

**Limitations.** An unfinished search is not evidence that the source language is wrong. More text helps only if the algorithm can use it efficiently.

**Next step.** Make impossible partial assignments fail earlier, then rerun the same inputs. The separate gate tests provide a sound basis for that change.
