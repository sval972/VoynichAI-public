# E698 — Exact uncertainty over missing spaces

## Plain-language explanation

**Question.** Can a character model consider possible word breaks without
requiring every proposed word to be in a dictionary?

**Approach.** For a small letter string, we considered every way of inserting
spaces between letters. Each resulting string receives a probability from a
fixed character model. The program adds these probabilities and separately
tracks the best space placements and their ties. We compared its shortcut
calculation with literally listing every possibility.

**Findings.** The final version agrees exactly on1,024 artificial cases covering
32,143 possible spaced strings. It also passes fixed long-string arithmetic
checks. The tests exposed and helped correct two implementation defects:
ordering displayed tied answers, and accumulated floating-point error.

**Limits.** This qualifies arithmetic and uncertainty handling. It does not
show that a model knows the correct words, recovers a key, or reads Voynich.
The probabilities describe the chosen model, not confidence in a translation.
No new actual medical or manuscript passage was analyzed here.

**Next step.** Qualify conservative probability bounds for longer strings, then
test any newly trained boundary-aware model on new fixed known-source controls.
The earlier models and failed preferences remain unchanged.

## Mathematical contract

[Protocol](../experiments/E698_SOFT_BOUNDARY_MARGINAL_PROTOCOL.md).
For a nonempty supported letter string x of lengthn, admissible renderings insert
zero/one ASCII SPACE at each of n−1 internal positions. No leading/trailing/
consecutive spaces. Every rendering is a distinct character string, scored
including BOS/BOS and EOS under a fixed alpha1/10 order2 prior.

The marginal is the SUM of probabilities of all2^(n−1) renderings. It is not
the maximum rendering probability or a count of paths. All probabilities are
positive; the total is bounded by1 as a subset of the model's possible terminated
strings. The best individual rendering probability, complete tie count and up
to two lexicographically first cut-list witnesses are tracked separately.
Cuts refer to observed letter offsets, with finaln included.

After consuming a letter, the two-character context ends either in the preceding
letter/current letter or SPACE/current letter. Thus at most two forward contexts
are needed. Probability mass and Viterbi tie counts are merged independently.
Observed letters remain unchanged. There is no finite word list, target or
semantic dictionary. Unsupported letters, empty input and observed spaces are
rejected explicitly.

## Qualification results

The final V3 implementation passes27 fixtures, including both discovered
regressions, a constructed exact weighted tie, Unicode and invalid-input checks.
The seed698 cases use alphabets2..4 and observed lengths1..8 with synthetic
space-containing training strings. All32,143 renderings are independently
enumerated and directly scored. Exact marginal/max/count/cut witnesses agree
in all1,024cases, including16cases with multiple best renderings.

For an empty-count uniform model with outcome probabilityp, the independent
closed form is p^(n+1)(1+p)^(n−1). Length64 exact arithmetic agrees with this
formula. Length4,096 log mass also agrees at the registered1e-10 tolerance;
the observed difference in this fixed run is0.0. Maximum small-case log error
is1.60e-14. A log result alone never certifies a close candidate ordering.

## Preserved failures and corrections

1. **V1 witness ordering.** Case17, observedAAAAAAA, trainingAA/BAAB, has16best
   renderings. Probability totals, best score and tie count agree, but V1 retains
   the wrong two displayed cut witnesses. Ordinary partial-list sorting is unsafe:
   an empty prefix sorts before[2], yet completed[7] sorts after[2,7]. V2 sorts
   partial witnesses with finaln as a sentinel before truncation. All probability
   and count equations remain unchanged. Original code/failure/diagnostic saved.
2. **V2 long-log precision and runner assertion.** V2 exact results pass, but
   length4,096 log error2.91948e-10 exceeds the registered1e-10. The runner wrongly
   used1e-8 for that stress check, so its successful exit is not a strict numeric
   qualification. This limitation is explicitly retained. V3 normalizes the two
   log states per letter and combines normalization increments with math.fsum.
   It inherits unchanged V2 exact logic and restores the original strict check.

The V3 correction-binding flag overstated its timing relative to code creation:
the specification and module were written together before the binding. The
binding preceded V3 tests/freeze/results. An additive
timing clarification
preserves that fact; the original flag is not silently edited. Original E698
registration precedes all implementations. No model, input case or tolerance
was changed to obtain a pass.

## Independent audit and scope

The saved-output auditor imports no producer DP or prior. It rebuilds synthetic
training counts, reruns every explicit rendering, checks all exact quantities,
compares V2/V3 exact outputs, checks both fixed formulas under the original strict
tolerance, and verifies both preserved failures and the timing clarification.
The V1→V2 source difference is exactly the declared partial-witness ordering fix.

Final qualification,
independent audit,
V1 counterexample,
V2 precision limitation.
All source-free cases, models, rendered strings and probabilities are retained.

Every storage guard is physically clean; the V1 failure is a logical assertion.
No actual-source training, key search, native/protected exposure, downloads,
image, GPU, Azure, external contact, publication or reset. This is qualified
infrastructure, not evidence for a manuscript language or word division.
