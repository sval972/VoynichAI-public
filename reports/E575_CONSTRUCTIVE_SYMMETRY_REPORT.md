# E575 — Some alternative readings are unavoidable from this evidence

The registered symmetry counts pass. For each of E574's two encoders, the three-word dictionary has 12 exact unit relabelings that preserve its lexical structure, producing six distinct reading vectors. The four-word dictionary has 24 relabelings and 24 reading vectors. All 72 constructed full-key records fit the observed words and preserve exactly the original codeword set. An independent whole-pair construction yields the same keys and messages.

This explains an unavoidable part of the earlier ambiguity. The three observed candidate words use six distinct units; two inventory units are unused. Permuting the three directed word pairs gives 3! = 6 alternatives, while swapping the two unused entries doubles the key count without changing the message. With four disjoint word pairs, 4! = 24 pair permutations remain. These are constructive lower bounds on the full model's alternatives, not a count of every compatible key or every possible message.

Every transformed codebook has the same set of codeword strings. Consequently these alternatives survive even if we supply the actual codebook's global decodability class. Clear character boundaries alone would not tell us which disconnected candidate word corresponds to an observed word. This is a limitation of dictionary membership and the selected structure, not a failure of exact search.

Eight correctness fixtures pass. Exhaustive enumeration checks all 40,320 unit permutations per case, including unused units. The independent audit does not import that enumerator; it constructs whole-word permutations and unused-entry swaps, verifies exact key sets, lexical images, occurrence domains and reading vectors. All four selected word images are distinct under each actual generator, so the message counts need no collision adjustment. Both storage guards close cleanly in about three seconds each. No new text, solver cap, model fitting, manuscript reading, GPU, Azure, publication or reset.

The proof note also records why shared structure alone does not guarantee identification: `{ab,ba}` is connected but admits a label swap, while an asymmetric chain can still have other boundary/codebook alternatives. A later connected sample must therefore measure remaining symmetries and full reading uncertainty rather than assume a unique answer.

## Plain-language explanation

**Question.** Why do so many rules fit the small known-text sample?

**Approach.** We deliberately exchanged whole candidate words and checked whether the writing rules still explained the same observations.

**Findings.** Several different readings must remain possible. Some additional rule variants change only unused entries and do not change the message at all.

**Limitations.** These are guaranteed alternatives within a constructed control, not the complete answer set and not Voynich meanings. Even a writing system with clear boundaries cannot resolve all missing information.

**Next step.** Register a known-text sample with shared character structure, retaining the same conservative solver limits and measuring any remaining ambiguity explicitly.
