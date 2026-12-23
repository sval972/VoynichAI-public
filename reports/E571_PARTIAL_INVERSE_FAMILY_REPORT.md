# E571 — Compact families preserve every compatible rule

The registered partial-key method passes independent full enumeration in all 1,536 source-free cases. Its 2,448 retained family records represent exactly the same 50,768 full-key records as E570. There are no omitted or invented keys. The maximum number of discovered partial states is 16, with nested equation work also recorded; this is not a fair general runtime comparison or a scalability proof.

A family fixes some entries and leaves the rest free within the supplied injective codeword domain. Every completion fits the observations because fully determined lexical words already witness each observed type. The independent audit expands all families, checks their union against all 120 full assignments per case, verifies each witness and completion count, and checks that no retained family strictly contains another.

The representation has two important limitations. In 212 cases families overlap, so adding their sizes would double-count rules. In 440 cases a single family represents multiple full keys. For vocabulary `[a,b,c,ac]` and observed `01`, four families have sizes summing to 64 but their union contains 63 keys. An empty observation yields one empty family representing all 120 prior keys, not evidence for one rule.

Witnesses are not exhaustive reading domains. With observations `0,01,1`, the family `{a:0,c:1}` certainly encodes `01` as `ac`. Its completion `b:01` also allows `b`. We preserve that counterexample rather than treating the convenient witness as a decoded word. Different completions may therefore add different reading choices.

Twenty-two correctness fixtures pass. The producer and independent audit each finished under the clean storage guard in about three seconds. No cap was reached. Conservative state, family, local-call and equation limits preserve CENSORED outcomes rather than certifying absence or uniqueness. The source-free proof note explains coverage, sound family dominance, completion capacity and overlap. The finite unit inventory, atom alphabet and common codeword length domain are supplied assumptions. No natural or native corpus, image, language prior, GPU, Azure, publication or reset was used.

## Plain-language explanation

**Question.** Can we keep every possible decoding rule without writing out large numbers of rules that differ only in entries the text has not determined?

**Approach.** We grouped rules by the entries already needed to explain the observed words, then compared those groups with a separate method that checks every complete rule.

**Findings.** The groups preserve all answers in these small tests. This makes a useful foundation for larger tests, while revealing exactly where apparent certainty would be misleading.

**Limitations.** These are artificial examples. One group can hold many rules, groups can overlap, and the word that demonstrates a fit may have other alternatives. Nothing here translates Voynich.

**Next step.** Qualify explicit reading queries and combinations of readings under one shared rule. Then consider known training text with artificially hidden character boundaries.
