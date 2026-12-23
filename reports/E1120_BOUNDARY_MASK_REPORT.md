_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1120 — Complete word weights improve prediction of the spaces

27 October 2026. First native execution v2: MASK_WORD_LAW_SUPPORTED; independent
audit PASS. Original v1 stopped at a source-free cost gate and remains parked.
Adaptive TRAIN evidence, no certified intermediate breakthrough or decipherment.

## Plain-language explanation

**Question.** Do the apparent word divisions carry structure beyond a local rule
about which shapes sit next to a space?

**Approach.** Remove spaces from an eligible training line, leaving every typed
sign unchanged. Give both predictors that same sign sequence and the original
number of words. One predictor scores spaces from two nearby signs on each side.
The other scores complete candidate words and the known q/y boundary tendency.
Each considers every possible placement of that many spaces. Learn on other
physical manuscript leaves and score the actual original spaces.

**Finding.** The complete-word law assigns better probabilities to the actual
spacing in both transcriptions. Its advantage is .0382 bits per available gap in
ZL and .0149 in IT; both fixed resampling ranges stay above zero. Its probabilities
for individual cuts also have lower mean squared error. This supports a specific
word-based account of spacing over the tested local graphic gap rule.

**Why it matters.** Earlier predictors received the word boundaries as answers.
Here the spaces themselves are predicted. The result limits one simpler local
gap explanation on these selected training lines. It is a new comparison in this
run, not a claim that researchers had never found word-like structure before.

**Limitations.** Both predictors still receive the full unspaced line and word
count. These are transcription codepoints, not verified historical letters or
linguistic words. The data have been studied repeatedly, and the transcriptions
describe overlapping manuscript pages. A stopped short-memory spelling law and
memorized word forms can both help the word predictor. Nothing has acquired a
sound, meaning or language, and no unknown passage has been read.

**Next step.** Separate those two possible sources of the gain: compare the
unchanged complete-word mixture with its character-only stopped-word component
on the same finite spacing task. That is a mechanism diagnostic, with no mixture
weight search or attempt to rescue E1118. Freeze it before new outcomes.

## Frozen manuscript decision

[Protocol](../experiments/E1120_BOUNDARY_MASK_PROTOCOL.md),
[v2 implementation addendum](../experiments/E1120_V2_VECTOR_EXECUTION_ADDENDUM.md),
[registration](../data/metadata/E1120_preregistration.json),
v2 code freeze.

The bounded review distinguishes E009–E011's supplied boundaries, E128/E713's
endpoint diagnostics, E1112/E1118's supplied word slots, and E700–E704's constructed
known-letter/word-division controls. No old key-search or model grid is rerun.
There is no claim of complete literature coverage or publication novelty.

GAP4 predicts each possible internal gap from a four-glyph context, backed off
through the adjacent pair to global cut frequency. WORD_QY uses the qualified
half-empirical/half-stopped-order2 WordPrior and the compact q/y event reweighting
for noninitial candidate words. Both are normalized over **every** nonempty
k-segmentation of the identical unspaced line. k and glyphs are supplied, cuts
and word lengths are targets. No greedy segmentation, maximum-length pruning,
favorable candidate list or target-boundary feature enters prediction.

The common mask target makes complete-mask losses directly comparable. A word's
likelihood alone would be an incomplete score: all alternative segmentations
contribute to the normalizer. Conditional marginal cut probabilities, rather
than the unconstrained local gap probabilities, enter the calibration check.

All 682 strict native ZL and 1,575 IT TRAIN lines remain under original E030/E005
memberships and five physical-group folds. ZL has 43 scored groups and 28,991 gap
opportunities; IT has 45 groups and 70,957. Related witnesses are kept separate.
Only EVA is tested: moving cuts through word-canonical STA could introduce a unit
boundary oracle. No original tokenization, unit mapping, source or split is edited.

## Full-mask probabilities and marginal calibration

Group loss sums line-level complete-mask bit losses within each physical group,
divides by its available internal gap opportunities, then weights groups equally.
Positive gain favors WORD_QY. Brackets are 2,000 fixed-score whole-group bootstrap
draws per witness, with no refit. They are not population confidence intervals.

| Witness | GAP4 loss | WORD_QY loss | Equal-group gain [resampling range] | Pooled gain |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | .115057 | .076878 | .038180 [.025346,.051973] | .029807 |
| IT EVA | .109729 | .094829 | .014900 [.009686,.020090] | .016003 |

The frozen primary requires gain>.01 and lower range>0 in both witnesses; it
passes. The lower endpoint need not exceed the .01 point-estimate margin, which
is explicitly separate in the protocol. All negative groups are retained: 2 of
43 ZL and 7 of 45 IT groups favor GAP4. No favorable weighting is substituted.

| Witness | GAP4 equal-group marginal Brier | WORD_QY equal-group marginal Brier | Improvement |
| --- | ---: | ---: | ---: |
| ZL EVA | .029458 | .020837 | .008621 |
| IT EVA | .028961 | .025134 | .003827 |

Lower squared marginal-cut error is better. Both strict improvements pass the
joint calibration criterion. Pooled errors also improve, by .007107/.004275.
Complete per-line marginals, scores, source pointers and group/fold contributions
are retained; these two metrics are related diagnostics, not independent studies.

## Initial cost failure and one bounded implementation continuation

Original v1 passed ten scientific checks but failed its fixed native-free cost
forecast: 918.25 seconds producer / 1,250.81 auditor for 3,000 synthetic lines of
128 glyphs and 20 words, above the 750-second qualification reserve. Its receipt
still says feasible=false. No v1 native source fit, mask score or output directory
exists. Its entire code/test/log identity is preserved in
the v1 park seal.

Before any native outcome, one explicit addendum allowed a vector implementation
of the same finite matrix sums. It changed no masks, word/context law, input,
threshold, tolerance, cap or scientific endpoint. Independent transposed recursion
and exact tiny-case comparisons passed; the same synthetic probe forecast
278.28/289.48 seconds. No smaller native sample or word-length bound was substituted.
This met the required continue/park decision after preparation, enabling actual
native execution. There is no third implementation or retuning loop.

The qualifier's historical timing dictionary key scalar is retained in v2 but
explicitly flagged as the independent **vector** auditor. It does not imply a
scalar native audit. Original scalar/exhaustive comparisons remain qualification
evidence. All v1 files stay byte-identical and the failed feasibility is not repaired.

## Independent verification and remaining scientific uncertainty

Thirteen scientific tests pass, including rational exhaustive tiny mask sums,
probability normalization, forward/backward cut marginals, singleton/all-cut/
no-cut cases, explicit support/count refusal, gap-context alignment, exact word
prior counts, proper q-event reweighting, fold/source isolation, opposite teacher
distributions, underflow stress and original/scalar/vector equivalence. The old
qualified word/EOS and independent prior-count instruments are reused, explicitly.

Native independent audit reconstructs exact source arrays/cuts/memberships,
all ten fitted word/gap snapshots, every proposed word segment weight, complete
mask partitions, conditional marginals, Brier scores, group losses and resampling.
It imports no production mask or score functions. Shared NumPy/runtime, input
sources and qualified E1112 word mathematics are not independent historical evidence.

Verified: 2,257 line identities, 99,948 local gap probabilities, 2,592,128 complete-
word segment log weights, 4,514 complete-mask densities, 199,896 conditional cut
marginals and 4,000 bootstrap draws. Maximum differences: 1.706e-13 in segment
logs, 1.244e-13 bits per line and 6.895e-14 in cut marginals, below frozen limits.
Largest expected-cut-count residual is 1.351e-12, below 1e-8; no rescaling.

Production computation/checkpoint receipt 77.91 seconds; producer exit including
output hashing 94.93 seconds. Audit 62.67 seconds including repeated identity
checks. Approximately 29.0 MB before the final manifest; all per-line checkpoints
process remains. No VAL/FINAL/provider TEST, image, retrieval, external contact,
publication, push, cloud or reset. E1117 and all earlier partials/closures remain.

**Observation:** this fixed word-mask law beats the fixed local graphic gap law
on both proper joint probability and marginal calibration, on reused TRAIN.
**Inference:** the local GAP4 version does not account for all spacing structure
captured by WORD_QY at this fitting budget. **Unresolved hypothesis:** whether
the incremental evidence requires lexical memory, longer token organization or
only short-memory spelling resets. The current result cannot distinguish them.

Close this exact two-law comparison without gap/context/shrink tuning. Register
one frozen empirical-word versus stopped-character ablation next. Positive adaptive
TRAIN evidence warrants this further prediction, not a heldout opening or a
breakthrough claim. Prior-art assessment and appropriate prospective confirmation
remain necessary for stronger claims under the project evaluation standards.
