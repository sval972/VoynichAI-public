# E328: proper backoff surface probabilities qualified on artificial data

Independent source-free arithmetic audit PASS; 4/4 registered gates PASS. This prepares a fair comparison of fixed representation hypotheses under shared regularization; no native fit or score is performed. [Frozen protocol](../experiments/E328_backoff_surface_qualification_protocol.md); [validation](../results/E328/v1/validation.json).

## Model and exact observations

Keep all five E263representations unchanged: RAW, the two fixed f/pabbreviation pairings and the two fixed allograph pairings. Each canonical source now uses exact role-unigram smoothing alpha1/10, role-last-character backoff strength20 and role-last-two-character backoff strength20. FIRST/OTHERline roles remain explicit. EOS generates length. The E263normalized spelling channel and Beta1/2counts/fallback remain unchanged; all spelling choices are charged on original surface strings.

These constants are design choices, not historical parameters or exact capacity matching. No old module, source, witness, corpus tokenization, rule or frozen result is overwritten. The six-token artificial training set and six-letter alphabet are fixed before outcomes.

Independent direct character loops reproduce all three fitted count tiers and spelling-choice tables. All1,198complete canonical-word/model/role cases,4,640surviving prefixes and1,966spelling variants agree exactly. All254reachable conditional contexts sum to one and have positiveEOSprobability above the conservative bound alpha/(N+V*alpha)*(20/(N+20))^2. Ten exact identities give complete word mass throughlength3plus surviving4-letter prefix mass equal to one. Every variant's probabilities sum to one, deterministic expansion returns its original canonical word and joint surface mass equals canonical mass times the full spelling-channel probability. Sixteen scientific fixtures pass, including unseen contexts/roles, invalid inputs, fitting once, empty words, channel preservation and an exact supported underflow example.

Registered gates:

- all1198_complete_4640_prefixes_counts_exact: **PASS**.
- all254_rows_10_mass_identities_channel_preimages_16_fixtures_valid: **PASS**.
- old_E263_channel_and_inputs_preserved: **PASS**.
- operational_300seconds_peak512MiB: **PASS**.

Producer0.457s /peak24.48MiB. Independent arithmetic1.010s /total45.052s;36,402prior bindings intact. Both guards closed without physical storage events. CPU only; no native/protected text, GPU, Azure, publication, researcher contact or reset.

## Limits, operational retention and next step

Correct probabilities do not identify a historical character equivalence, sound or language. The earlier E263fixed abbreviation predictions and E264higher-RAW-memory predictions remain negative results. E329independently establishes that current full documentary exclusions leave only four eligible TRAINgroups and originalfolds0/2empty; the larger five-fold question is not run or rescued.

A local commit-operation receipt recorded a newer HEAD while a prior command's final lookup was pending. Both actual commits and all471E327scientific artifact hashes were intact; a separate verified v2receipt names the actual E327commit, preserving the original receipt. Future Git mutations wait for complete process closure. No scientific source or result changed.

Next consider separately registered E330limited leave-one-group-out engineering pilot on the four eligible groups, with a frozen witness/token support gate and fully recomputed matched baselines. It cannot reproduce the earlier broad comparison or provide whole-manuscript confirmation. If support fails, preserve it rather than weakening the gate. E327's changed-channel refusal-power failure and high-confidence unrefused cases remain a separate practical calibration limit; continue historical/physical and semantic grounding.

## Plain-language explanation

**Question.** Can all competing character explanations use the same fair fallback when examples are scarce?

**Approach.** Build that probability model, make it generate lengths and spellings, and check small examples with an independent calculation.

**Findings.** Every check agrees and all probability is accounted for. The model is ready for a limited test if the permitted training material has enough examples.

**Limitations.** This is mathematical preparation, not evidence that two handwritten signs are the same letter or a translation. The larger native test failed data readiness.

**Next step.** Freeze a small, clearly labelled pilot on eligible page groups, check its support first and preserve any failure.
