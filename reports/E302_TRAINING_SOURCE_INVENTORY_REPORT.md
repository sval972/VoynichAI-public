# E302: preserved training-source inventory and exact row sharing

Independent source/row/transformation-retention audit PASS; 4/4 registered gates PASS. This is metadata from the already exposed historical development source, not a Voynich character classification or language result. [Protocol](../experiments/E302_training_source_inventory_protocol.md); [validation](../results/E302/v1/validation.json). E301 running parameters and all earlier source versions remain unchanged.

## Preserved inventory

The original fold-zero source contains 12,675 distinct words/50,672 weighted occurrences, 215,639 codepoints and 266,311 character-plus-EOS events. All130 original codepoints remain, including upper/lowercase, other letters, private-use symbols, combining marks, punctuation and one mathematical symbol. Unicode labels are runtime Unicode15.0.0; they do not interpret private-use glyph meanings. The independently reconstructed counts equal the immutable E269 snapshot exactly.

| Unicode category | Distinct codepoints | Weighted occurrences |
|---|---|---|
| Co | 17 | 649 |
| Ll | 61 | 213403 |
| Lo | 19 | 36 |
| Lu | 28 | 1202 |
| Mn | 1 | 2 |
| Po | 3 | 346 |
| Sm | 1 | 1 |

The most frequent23 characters account for at least95% of training character mass; 35 reach99%. This does not license deleting rare characters: the source assigns positive mass to all130 at every context and their paths are included in exact evidence.

## Exact storage opportunity

Order two requires17,031 context identities including absent rows, with131 next-token choices each. There are1,409 observed contexts, 1,031 distinct complete count vectors and1,031 distinct complete smoothed probability vectors. Only4,145 exact Fraction values are needed. Every context→count row→probability row relation and every unique complete row is saved; positive transitions and row sums exactlyone are checked.

The dense representation has2,231,061 context/token entries. Complete unique probability-row entries plus context pointers total152,092, or6.817% of the dense entry count. This passes the prospective35% threshold. Counts are representation units, not measured bytes or decoder speed. Python object/dictionary overhead, temporaries, reverse inference states and large rational denominators may still dominate. No decoder has yet adopted this representation.

## Unadopted Unicode relations

Whole words are transformed separately and every original/count/output relation is retained. No corpus/source/tokenization version is replaced.

| Candidate, NOT_ADOPTED | Output alphabet | Changed weighted words | Collision groups | Original types in collisions |
|---|---|---|---|---|
| NFC | 130 | 0 | 0 | 0 |
| NFC_CASEFOLD | 101 | 10145 | 385 | 781 |
| NFKC_CASEFOLD | 101 | 10145 | 385 | 781 |

NFC leaves all words unchanged. Both casefold candidates merge385 groups involving781 original types. Their smaller alphabet is not evidence that those distinctions are semantically safe to remove. Candidate outputs are exploratory metadata only, not scored models or a chosen representation. Normalization runs use the same recorded Unicode library in producer and audit; Unicode specifications are not independently validated here.

Registered gates:

- original_inventory_context_events_retained: **PASS**.
- positive_normalized_exact_rows: **PASS**.
- shared_probability_entries_and_context_pointers_le_35pct: **PASS**.
- all_transform_relations_mass_retained_not_adopted: **PASS**.

The audit independently checks2,231,061 probability/context bindings, 38,025 original/transformed relations and130 character rows, without importing the census or reverse kernel. 34,694 prior hashes are intact. Census numerical time2.720s; closed guarded producer/audit wall times4.921/45.759s. No storage event. No targets/native/protected words, downloads, fitting, GPU/Azure or publication.

## Decision

Qualify immutable probability-row and Fraction sharing as a separate implementation experiment, retaining every original context/codepoint and checking exact old/new scientific vectors. Historical execution must then be measured afresh against preserved E301 failures; storage opportunities alone do not rescue inference. The older unexecuted E302 compact-row draft remains a design, not qualified code. No language/key/sound/meaning follows from this census.

## Plain-language explanation

**Question.** Is the model repeatedly storing the same numbers, and what would spelling simplification lose?

**Approach.** Count the preserved training text, compare full probability rows exactly, and list possible spelling merges without applying them.

**Findings.** Shared rows would require about6.8% as many entries as the current dense table. Many rare symbols remain part of the model. Lowercasing merges hundreds of distinct spellings.

**Limitations.** Fewer stored entries do not guarantee fast calculations. Spelling merges may erase meaningful differences. This is a known historical source used to test methods; it does not decipher Voynich.

**Next step.** Test a compact exact representation against every existing correctness control, then measure its real resource cost.
