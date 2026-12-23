# E1165 — Two-part word production ready for native TRAIN evaluation

31 October2026, cycle15block3. PREPARATION_ONLY/READY; native frames unopened
and unhashed in this study. Execute after local packet commit, not an endpoint.

## Plain-language account

**Question.** Does independently combining learned beginnings and endings make
better complete-word predictions than keeping their original pairing?
**Approach.** Give every fitting word of length>=2every internal split with equal
weight. Compare independently redrawing the two parts with intact word reuse;
their separate part distributions and initial-character probabilities agree.
Use other training groups only, sum all possible splits and retain a proper
strong-baseline fallback. Firstword/word lengths/line counts are all charged.
**Finding so far.** Mathematical controls pass, including exact part tables,
normalization, ambiguous split multiplicities and an independent-pair control
where the two laws agree. Native predictive evidence is still absent.
**Why it matters.** This tests an explicit productive-composition rule against
its intact-pairing control, rather than assigning morphemes or choosing a fitted
latent state count. It earns priority only if it also beats the strongest spelling
baseline. **Limitations.** Random internal cuts are a declared recipe, not native
segmentation or linguistic evidence; local join distributions/lengths can differ.
No recurrence adequacy, historical mechanism, language or meaning is established.
**Next step.** Commit freeze, run one producer and one audit on the two named
derived TRAIN frames, close the new passes, interpret and continue the run.

Fifteen checks pass: six new exact composition/isolation/support/decision/pass
checks plus nine reused baseline word-kernel/first-mass/rate-integral checks.
Producer integer common-denominator tables versus auditor explicit Fraction
joint paths agree on every control. New part tables will be fit from other-fold
TRAIN; old spelling profiles, priors/count law and teacher/metadata stay immutable.

Invented2000distinct parent types of lengths2..64,25000queries and degree5000
rate benchmark: forecast89.131s producer/75.670s auditor, below750s admission,
hard900s/128MiB/250Mcoefficient updates unchanged. Includes reused qualified
kernel allowances61.3865/41.7279s,20part builds and16rate5000costs. No native pilot.
An initial source-free helper consumed its index while constructing digits,
accidentally making length2words; the fixture's max64assertion caught it before
any benchmark timing or source read. Original helper/failure note preserved;
correction retains the original protocol dimensions, no native algorithm change.

Both known SHA histories returned UNKNOWN_INDEX_COVERAGE, then manual completed
E1134/E1153/E1159 source closures reviewed. Four NEW aggregate TRAIN passes remain
unused (one producer/auditor per file); old passes0stay closed. No raw/teacher/
E007/VAL/FINAL/provider TEST/image/STA/source retrieval. All artifacts local.
Official usage9%USED=91%REMAINING, secondary unavailable; continuous run continues.
