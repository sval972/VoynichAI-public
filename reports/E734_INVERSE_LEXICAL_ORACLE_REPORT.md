# E734 — Without supplied word order, alternative readings multiply

16 October 2026. COMPLETE; fixed inverse-oracle control CLOSED. P0–P3 pass.
Known sound units and deliberately supplied vocabulary oracles; no unknown
key, language identification, historical accuracy or Voynich decipherment.

## Plain-language explanation

**Question.** Our earlier check was given the proposed words in their correct
order. What happens if the program receives only a vocabulary and the joined
sound stream, and has to find the word sequence itself?

**Approach.** We kept the same rules and examples. One version received just
the unordered word types from that passage, a very strong hint. The other
received all 2257 word types in the exposed TRAIN sample. Neither received the
passage's word order or word counts during the search. We counted all allowed
analyses and then compared them with the provider's proposed sequence.

**Findings.** With the broader vocabulary, 163 of the 207 previously compatible
passages admit another word sequence. Only 44 retain the provider's sequence
as the sole sequence within this model. The same vocabulary also parses 47 of
the altered controls. All counts and returned examples passed a separate audit.

**Significance.** Even with known sounds and a vocabulary containing the
expected words, finding a possible parse does not establish the intended
reading. A bigger vocabulary helps fit more text and also creates more
alternatives. We will need independent constraints and semantic grounding to
choose among candidates in an unknown manuscript.

**Limits.** Both vocabularies deliberately contain the examples' proposed
word types; they are supplied hints, not independent dictionaries. The corpus
annotations are uncertain, and the program has no grammatical or meaning
ranker. This is not translation accuracy or a result about Voynich's language.

**Next step.** A separately registered control can remove another major hint:
the sound-to-symbol mapping. Test one known-language artificial cipher under
the fixed rules and vocabulary, with explicit search limits and key ambiguity.
Do not extend this completed vocabulary grid or claim that the same assumptions
hold for Voynich.

## Fixed population and vocabulary oracles

All 534 E732 blocks remain present: 526 ready and eight not run under their
unchanged old dispositions. Each ready block has two actual/negative surface
queries under each of two vocabularies, giving 2104 inverse queries.

- **LOCAL_TYPES_ORACLE:** the passage's unordered unique unit-word types;
  no order, number of words, or type multiplicities are supplied to search.
- **EXPOSED_TRAIN_TYPES_ORACLE:** the union of unit-word types in all 526 ready
  blocks, yielding 2257 types. Every case/group/pair/child-line/original-spelling
  origin is retained, including uncertainty strata and aliases.

These are transductive vocabulary oracles. Equal converted unit strings are
explicitly collected as types while their distinct original sources remain
linked. No raw transcription/witness was replaced, no frequency ranking was
trained, and no independent held-out lexical generalization is claimed.
Provider annotation generation may use corpus-wide information; this control
opened no new protected source or global dictionary.

## Exact inverse relation and checks

The relation uses the same compact source triples and optional identity as
E732, now over an unknown nonempty word sequence from the selected lexicon.
Reuse of a word is unrestricted. Prefix/suffix consumption stays disjoint;
the explicit internal empty-right rule remains allowed. There is no full
splitter, morphology, grammar/meaning ranker, or provider-sequence hint.

A trie indexes emitted strings. The inverse graph counts all labelled
lexical/rule analyses exactly, and returns one canonical first witness.
Zero emission is possible only for an identity step that consumes an entire
anticipated prefix and resets it, so it cannot create an invisible loop.
Known-unit segmentation is a strong oracle; no sound values are inferred.

For an actual target, old E732 count `M` covers every rule derivation for the
provider's fixed word sequence. Inverse count `N` covers all word sequences.
Both supplied lexicons contain the provider's word types, so `N >= M`.
If `N > M`, at least one different unit-word sequence exists. If `N == M > 0`,
the provider's sequence is unique **relative to that vocabulary and relation**,
even if multiple rule derivations exist. `N` is not a count of distinct
word sequences, meanings or translations. A separate post-search diagnostic
supplies an alternative witness when one exists; it does not rank the first
returned answer using the provider.

## Results

| Result | Local word-type oracle | Exposed TRAIN type oracle |
|---|---:|---:|
| Actual targets with at least one analysis | 208 | 247 |
| Old compatible targets retained | 207 | 207 |
| Old compatible targets with alternative word sequence | 5 | 163 |
| Provider sequence unique within the model | 202 | 44 |
| Old incompatible targets with an alternative analysis | 1 | 40 |
| First returned word sequence equals provider | 205 | 85 |
| Frozen altered targets with an analysis | 2 | 47 |

All 526 actual and 526 negative queries under each vocabulary completed
exactly, without query or provider-diagnostic censoring. Larger-vocabulary
counts never decrease. Alternative analyses for previously incompatible
targets are alternatives to the provider, not proved correct readings or
annotation errors. The first-witness agreement numbers are descriptive;
the witness ordering is deterministic and has no meaning-based preference.

Under the broader vocabulary, actual positive counts by old quality/layer
strata are 29/29 complete-unflagged/exact, 214/485 flag-present/exact, and
4/12 flag-present/layer-mismatch. Negative positives in the same strata are
8, 38 and 1. These are fixed synthetic controls, not natural-language error
rates or independent historical evaluations.

The largest labelled analysis count across the queries is 216. It must not
be described as 216 distinct translations. Homonyms, grammatical ambiguity
and annotation alternatives are outside this unit-word-level uniqueness test.

## Audit, resources and disposition

All 33 scientific fixtures pass. The independent audit imports neither the
producer inverse nor its compiler. It rebuilds a flat emission dictionary and
uses backward substring/memoized counts, rather than the producer trie and
forward reachable graph. It verifies all 2104 counts, 527 compiler receipts,
504 main witnesses, 209 alternative witnesses, all vocabulary origins,
provider comparisons, population/negative bindings and monotonicity checks.

The broad compiler has 35 incoming-prefix indices, 51902 transition records
and 58062 trie nodes. Producer CPU time was about 6.513 seconds; the independent
audit took about220seconds including guard overhead. Both stayed inside the
registered phase limits; storage guards were clean. Journals and checkpoints
are retained. No new corpus/source, install, GPU, Azure or reset was needed.

All registered ambiguity/flexibility predictions pass. This removes the
supplied word-sequence oracle in a controlled known-unit setting, while keeping
the stronger vocabulary oracle explicit. The fixed scope is closed. Unknown
glyph units, symbol/sound mapping, language, authentic vocabulary and semantic
grounding remain separate unresolved steps toward decipherment.
