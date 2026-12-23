_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E277: latent abbreviation-choice inference qualification

2026-10-04. New source-free software qualification before a historical unpaired-fit control. E267–E274 supplied annotated expansion paths; this study removes per-observation path labels while retaining known action topology and a known normalized source-word prior. No unknown language identification, native fitting or new historical annotation is claimed.


Cases: topology A=(aa→x), B=(ab→x), C=(a→z). Fixed source weights a1,b1,aa2,ab2,aab2,aba2,abab2 (sum12). Source-free data are exact expected output counts at mass1000, generated at rational marked weights2,1/2,3. Do not sample, tune or use their hidden paths in fitting. Exact exhaustive comparisons cover all63binary words length0..5, all emitted strings, and two fixed rational parameter vectors. Independently check probabilities, conditional expected action/opportunity counts, candidate posterior and training sufficient statistics by full path enumeration. Test unsupported observations, multi-character consumption, duplicate-output paths, empty input, posterior ambiguity, normalization and source-weight scaling rejection.

Predictions registered before new outcomes: (1) every dynamic-program probability/expected-count result matches exhaustive enumeration within1e-10; (2) all60penalized marginal-objective updates are nondecreasing within1e-8; (3) final penalized objective exceeds initial by at least1e-3; (4) at least one observed string retains two positive canonical posterior candidates. These qualify implementation or latent uncertainty, not meaningful text or recovery. Report unpenalized data loss separately from ridge; no parameter-accuracy gate (regularization biases it).

