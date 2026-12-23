# E376 — Ordered joint substitution constraints match exhaustive references

G1–G4 PASS in the exact finite mathematical qualification. All98,304cases match independent injection enumeration;144,384partial-key entries,28,880no-solution cases and184,320root candidate-support entries are retained. Fourteen source-bound fixtures pass; threeexplicit capped controls retain CENSORED rather than declaring impossibility. This qualifies a solver, not a manuscript reading, language or historical cipher family.

The test covers all4,096subsets of twelveplaintext words over x/y/z of lengths1/2, crossed with24fixed query families over a/b: sixsingletons,15distinct pairs and threefixed triples. Each satisfying solution is an injective mapping over observed cipher characters that decodes every query in order into the exact supplied finite dictionary. Unused characters are not assigned. Complete solution sets, ties, zero-solution cases and root supports are retained; no probability, frequency tie-break or preferred language appears. Maximum16backtracking nodes in this tiny family is an observed computational count, not a bound for large dictionaries.

This differs from E071/E076's alphagram searches, which allowed within-word reordering. Joint ordered constraints can reject cases where each word independently has a plausible match but no single unchanged injective mapping explains them together. A zero result applies only to the supplied dictionary and explicit mapping family. Missing vocabulary, uncertain actual signs, spelling variants, abbreviations, allographs, reordered encodings and other mechanisms are not excluded. Existing source/key naming ambiguities, including E324, remain unchanged. The solver cannot infer sounds or meanings from an arbitrary alphabet label.

The independent oracle enumerates all plaintext assignments for only the used cipher characters, decodes whole ordered queries and checks exact dictionary membership. It checks word-pattern candidates using all pairwise character-equality relations rather than importing the production canonical-pattern/backtracking module. The oracle reconstructs both the dictionary-subset universe and query-family identities. This is exhaustive for the frozen tiny family, not for arbitrary alphabets, Unicode orthographies or source vocabularies. The zero-found capped case still has sixactual solutions, so unfinished work is explicitly distinguished from no-match.

Producer mathematical work8.857s/auditor5.682s; guarded workers11.014/7.019s, no physical storage events. All generation parameters/code/test sources were frozen before execution. No real language corpus, native/protected text/image, source/tokenization change, GPU, Azure, new download, publication, contact or reset. Scoped seal freshly verifies frozen inputs and new artifacts and links previous manifests without fresh global historical byte revalidation.

## Plain-language explanation

**Question.** Can we check whether several possible word readings use one consistent letter mapping?

**Approach.** Build tiny artificial dictionaries, try every possible dictionary and all allowed letter assignments, then compare the solver with a separate exhaustive calculation.

**Findings.** Every answer agrees. The solver keeps all possibilities and correctly marks searches that stop before finishing.

**Limitations.** We supplied the dictionary and a simple one-letter substitution rule. Real words may be missing, and Voynich signs may represent something more complicated. No manuscript text was used here.

**Next step.** Test known natural-language examples, including missing-word controls. Then separately freeze a limited joint test of the sixexisting manuscript candidates, with no spelling repairs or language claim from a dictionary match.
