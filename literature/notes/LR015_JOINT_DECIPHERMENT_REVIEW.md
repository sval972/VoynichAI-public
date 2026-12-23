# LR015 — Established methods for separating search errors from scoring errors

2026-10-04. Registered bounded primary-source review: four queries and five source opens, now exhausted. Five complete tool-return strings and their ordered chunks are preserved with checksums. This is documentary reading, not a reproduction of published experiments. No downloaded solver, new training data, native measurements, CAL or FINAL exposure, or change to active E233.

## Verified primary methods

**Ravi and Knight (2008), _Attacking Decipherment Problems Optimally with Low-Order N-gram Models_.** Their integer program finds a globally optimal substitution key under a specified low-order language score when optimization completes. The setup fixes word spaces and assumes a bijective letter substitution. A correct optimization can still return incorrect text because the score is inadequate. Early termination can also leave a search error. We read the returned method and result excerpts through PDF line 425; later sections are unexamined. We have not installed their solver or reproduced their accuracy. The fixed-spacing model does not directly cover our ambiguous component groupings. [Primary paper](https://aclanthology.org/D08-1085/).

**Berg-Kirkpatrick and Klein (2011), _Simple Effective Decipherment via Combinatorial Optimization_.** They alternate alphabet correspondences, lexical matches and edit alignments between two word lists. Dynamic programming and combinatorial optimization solve individual blocks, while the overall objective remains nonconvex; random restarts address local optima. This is related in principle to alternating our key and reading, but our greedy key swap is not their globally optimized block. Their lexicon inputs and mapping restrictions are different. We read the returned abstract and method excerpts through PDF line 430, not all later evaluation material. Their results are neither a Voynich solution nor evidence that our current implementation will recover its key. [Primary paper](https://aclanthology.org/D11-1029/).

**Nuhn, Schamper and Ney (2013), _Beam Search for Solving Substitution Ciphers_.** They extend partial keys, score fixed character sequences and prune to a bounded beam. Their simple bound uses nonpositive log probabilities; it cannot be copied unchanged to our positive odds weights or variable-length readings. They evaluate bijective letters, homophonic symbols and word substitutions. Their letter benchmark fixes spaces, and their conclusion leaves general n:m mappings for future work. Wider context can fail with a narrow beam because few sequences are fully assigned early. They distinguish mapping error from frequency-weighted text error. Returned text covers the method, evaluation and conclusion, including the beam-width dependence; no local replication or speed claim follows. [Primary paper](https://aclanthology.org/P13-1154/).

## Implications for this project — our inferences

These papers help frame an existing distinction, rather than establish a new language hypothesis. A failed reading can arise because the objective prefers a wrong answer, because search misses a better answer, or because the assumed cipher family cannot express the source. We must test those possibilities separately. A globally optimal answer is optimal for a model, not proof of meaning.

E232 already demonstrates that improving a key while fixing a reading can stop despite a nearby improvement that requires changing both. A beam or globally certified search is a possible later alternative. Before scaling either, we need a qualified objective, valid bounds, an explicit resource budget and small exhaustive known-answer checks. More restarts alone do not repair an objective that ranks wrong text above truth.

E234 identifies an implicit length preference in the existing score. It warrants a prospective known-key parsing control with normalized character factors. That diagnostic was planned independently of E233 outcomes. E233 must finish unchanged; its failure or success must not be rescued retrospectively by a new score. Normalizing character rows still does not supply the original encoder likelihood, a stopping prior or semantic rejection.

Key accuracy and text accuracy need separate accounting. Unseen labels in an ordinary fixed substitution can have indistinguishable completions. In an ambiguous codebook, however, a label absent from the actual text may still appear in an alternative legal reading. E233 therefore distinguishes truth-observed labels from all labels that can occur on any complete parse. This refinement is our local qualification, not a claim reproduced from these papers.

The project should not claim novelty for generic key/segmentation alternation, language-model decipherment, partial-key beams or integer-program search. A possible paper would need a narrower contribution: exact ambiguity and failure certificates, controlled recoverability under explicit assumptions, and negative controls. Novelty, external replication and publication remain unestablished.

## Exposure and access limits

Public cipher examples and source passages appearing in the returned papers are DOCUMENTARY_PUBLIC_DISCOVERY. They are excluded from fresh feature design, key selection, aggregate native reports and confirmation. The retained search strings contain other leads; their methods, data, licenses and implementations remain unexamined and are not adopted here. No quantitative headline from another paper is transferred into our benchmark. The bounded review is complete; further reading requires a new scope.

## Plain-language explanation

**Question.** How have earlier researchers searched for hidden keys, and what can we learn from their failures?

**Approach.** We read primary papers describing exact optimization, alternating guesses and keeping several promising partial keys at once. We preserved exactly what was available to read.

**Findings.** There are established ways to search beyond a single guess. But even the best-scoring answer can be wrong if the score or assumed cipher is wrong. A wider language model also needs enough search capacity.

**Limitations.** These papers study specific ciphers with assumptions that Voynich may not satisfy. We have not reproduced their results or discovered the manuscript's language.

**Next step.** Finish the active controlled experiment, test the scoring correction separately, then choose a stronger search only if the evidence shows that search is the remaining problem.

[Frozen scope](LR015_joint_decipherment_scope.md), retention manifest.
