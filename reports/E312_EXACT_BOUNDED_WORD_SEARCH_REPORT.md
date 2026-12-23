# E312: complete exact word selection for multiple writing actions

Independent exhaustive word/path and prefix-certificate audit PASS; 4/4 registered gates PASS. All692 source-free comparisons have exact complete wordmode/support/winningjointmass,70048 original terms/8312 labelled writing paths. [Prospective protocol](../experiments/E312_bounded_word_search_protocol.md); [validation](../results/E312/v1/validation.json). No corpus, native/protected text or historical performance result.

## Method and proof scope

For output length m, each compatible original has length<=B*m, since every writing action emits at least one codepoint and consumes at mostB. Exact source continuation maxima V_t include proper EOS; H_r=max_t0..r V_t. A prefix's sourceprobability times H_(B*m-prefixlength) bounds each descendant word's sourceprobability. Because the normalized writing channel has q(output|word)<=1, the same quantity bounds its wordjointmass.

Best-first search retains every Unicode source character. It scores complete original words with an exact suffix DP that adds all labelled background/rule/literal writing paths; nonmatching eligible rules remain in all denominators. Initial candidates are source-mode words at each length, the literal query if possible and finite supplied rule spellings. They are seeds, not a restricted dictionary. No hidden original length or truth enters search. Only branches with exact upperbound STRICTLY below the incumbent are cut; equal-mass candidates remain eligible until Unicodelex ties are settled. Thus this chooses a sum-of-paths word, not a best individual writing path.

The certificate saves scored words, expanded prefixes, cut branches and final frontier. An independent auditor reconstructs source counts and exact continuation bounds without importing producer source/maximum/search helpers. It verifies all children of every expanded prefix are classified, each other prefix has an expanded parent, all expanded terminal words are scored, and every cut/completed-frontier bound is strictly below the winning jointmass. This proves no unscored eligible word can beat it or tie earlier lexically. The bound is mathematically valid but deliberately loose; historical resource feasibility remains unmeasured.

## Qualification and honest incompleteness

All692 E295 controls retain original source/counts/alpha/weights/epsilon/bounds and queries;70048 originalterms and8312 paths are independently enumerated. 15,678 exact prefixbounds and 10,501 scored words checked against explicit forward paths. Sixteen scientific fixtures cover empty/literal/multiunit/Unicode cases, exact ties, word-versus-path distinction, source isolation, positive underflow, unsupported output, nonmatching denominators/invalid inputs and rejection of a false bound, missing child or wrong writing mass.

Two deliberate one-expansion limits retain the complete frontier and exact lower/upper bounds. They return **no verified mode, no winning mass and null support**, rather than claiming zero or success. Exhaustive references put the actual greatest jointmass inside each saved interval. These maximum-word jointmass bounds are not evidence, posterior probabilities or confidence calibration. Empty uniquely selects empty; unreachable output is proven unsupported by supplied literal/unit segmentation.

Registered gates:

- all692_complete_word_modes_support_and_jointmasses_exact: **PASS**.
- all_complete_and_two_incomplete_prefix_cover_certificates_exact: **PASS**.
- all16_fixtures_and_two_limit_frontiers_pass: **PASS**.
- operational_300seconds_1GiB: **PASS**.

Producer 7.842s/peak43.31MiB; independent numerical audit 5.801s. Closed actualPID guard walltimes 10.955/47.930s/no physical storage events; 35,100 previous hashes intact. CPU only/no GPU/Azure/download/fitting/native/protected text/publication/contact/reset.

## Next decision and limitations

Register the small E313 historical resource pilot only after this sealed audit, preserving the four fixed E301 queries/source/rules and modest per-query expansion/time/memory caps. An exact method may still be too expensive; every incomplete frontier will be retained. If needed, separately qualify a writing-aware admissible bound before adoption. Supplied-source success does not identify the unknown Voynich source language, literal glyphs, abbreviation rules or meaning. Earlier probability/resource/recovery failures remain unchanged; no newly decoded native passage.

## Plain-language explanation

**Question.** Can we choose a complete original word from several observed symbols, while adding every possible way it could have been abbreviated?

**Approach.** Search words, discard only branches mathematically unable to win, save the proof, and compare with exhaustive small examples.

**Findings.** All692 cases pass exactly. We also check that an unfinished search reports its limits honestly rather than pretending to have a verified answer.

**Limitations.** These examples supply the language and writing rules. We have not yet measured whether the longer-word search works efficiently on the larger historical source or established any Voynich reading.

**Next step.** Run a small historical resource pilot and use any preserved failure to choose the next separately tested improvement.
