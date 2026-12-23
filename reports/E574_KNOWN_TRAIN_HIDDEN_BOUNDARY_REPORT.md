# E574 — Hidden boundaries work on known text, but the evidence leaves many rules

The first mechanically selected known-training pilot preserves the real generator in all four returned covers. Three cases finish completely and agree exactly with independent literal word-split relations. One expanded-lexicon case reaches the registered 256-family cap. Its 225 unanswered reading queries remain UNKNOWN_CENSORED; no limit was enlarged and no negative answer was inferred from its partial cover.

| Constructed encoder | Dictionary | Production result | Independent complete families |
|---|---|---:|---:|
| Uniquely decodable suffix code | First three words | Complete: 240 families | 240 |
| Same code | Add unused fourth | Censored: 256 families | 960 |
| Non-uniquely-decodable code | First three words | Complete: 24 families | 24 |
| Same code | Add unused fourth | Complete: 96 families | 96 |

The independent auditor finds a complete rule missing from the capped cover, so the all-four complete-coverage flag P3 is false. This preserves the censored result rather than regrading it. For each of the three COMPLETE cases, the registered conditional equality requirement passes. Every retained capped family is sound. Adding the fourth candidate preserves all base-compatible rules under the fixed inventory/domain, independently checked in both encoder arms.

The source is the already exposed 718-occurrence Sanskrit training material from E498. The fixed selection rule chooses four distinct two-BASE_MARK word types at occurrence indices 30, 36, 37 and 49. Their literal strings are `अपि`, `स्यु`, `एवं`, `यदि`; these are input labels, not proposed Voynich readings. All eight underlying units are distinct across the four selected words. The supplied inventory has eight units and 254 allowed binary codewords of lengths one through seven. No normalization, source change, sound mapping or new protected text is involved.

That disjoint structure is an important limitation. A word's units never constrain another selected word, leaving word-assignment permutations and many possible boundary placements. The experiment therefore does not establish useful key recovery merely because the actual rule survives. A later control should deliberately measure shared-unit structure, with its selection rule frozen before solving, rather than silently replacing this sample.

Actual codebook decodability and lexical reading remain different questions. The suffix code is globally uniquely decodable; the other code has an explicit collision. Nevertheless, under each actual generator, each observed type has one candidate word in this tiny lexicon and the actual rule gives one occurrence-reading vector. Across other compatible rules, many alternatives remain. Global codebook ambiguity alone does not force ambiguity within a particular finite dictionary.

Eight new scientific fixtures pass. Before any known inference, the independent relation oracle agrees with all 1,536 earlier source-free cases. Inputs and separate truth records are frozen before inference; the producer loads no actual codebook, source alignment or cuts. It retains every found family and all marginal/joint query results. The independent audit reconstructs selection and unitization directly, checks complete unions, sound partial families, monotonicity and all 716 reading queries; unknowns remain unresolved by production. Producer and audit close under clean storage guards in about 13 and 17 seconds. No GPU, Azure, manuscript text, publication, contact or reset.

## Plain-language explanation

**Question.** Can the method handle known writing when one character occupies several marks and the boundaries are hidden?

**Approach.** We took four words by a fixed rule from text already used in the project. We made artificial writing systems, withheld their rules from inference and checked the results separately against the known answer.

**Findings.** The real rule remains possible. Three cases were checked completely; the fourth has more alternatives than the preset limit. The sample also reveals why too little shared character structure leaves many answers possible.

**Limitations.** Keeping the right rule among many alternatives is not recovering the right rule. Correct underlying character units and a tiny known dictionary were supplied, so this does not identify Voynich units or meanings.

**Next step.** Quantify the unavoidable alternatives caused by disjoint units, then register a control that contains shared character structure. Keep the present cap and uncertainty unchanged.
