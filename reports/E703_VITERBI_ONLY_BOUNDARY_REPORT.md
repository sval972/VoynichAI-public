# E703 — Exact best word divisions without total-mass arithmetic

## Plain-language explanation

**Question.** Once letters are available, can we efficiently find the model's
preferred word breaks while preserving ambiguity?

**Approach.** We kept the same space-aware model and allowed space placements.
The new reader computes only the best rendering, its full tie count and two
example word divisions. A separate backwards calculation checks the answer.
It does not calculate the sum of probabilities across all divisions.

**Findings.** All1,024 small cases and four fixed stress/timing cases agree with
the original full calculation and independent backwards reader. Twenty-six
focused tests pass, including the earlier tied-witness ordering regression.
The fixed local timing probes use less work; no general speed claim follows.

**Limits.** Correct arithmetic does not mean the model knows the right words.
This qualification uses artificial letters only, and neither recovers a key
nor reads Voynich. The best rendering score is not confidence in its meaning.

**Next step.** On new known-source controls, supply the letters but hide the
original word breaks. Measure the model's word divisions separately from key
recovery, and retain all tie/uncertainty information.

## Fixed contract and checks

[Protocol](../experiments/E703_VITERBI_ONLY_BOUNDARY_PROTOCOL.md) was registered
while E702 ran, before its labeled outcomes. No active model/search was changed.
The same order2/alpha1/10 prior, BOS/EOS, internal zero/one-space language and
input rejection rules are used. At most two forward contexts are necessary.
Exact rational maximum probability, tied-best rendering count and first two
lexicographic completed cuts are preserved. Partial witnesses retain E698V2's
finaln sentinel ordering. Total marginal probability is intentionally omitted.

The independent oracle works backwards from EOS through suffixes and direct
conditional probability products. Complete suffix witnesses already end atn;
ordinary lexicographic order is therefore valid under common prepending. It
imports no producer prior or DP. Its results agree with both the new reader
and original E698 full exact outputs on every saved finite case.

The1,024 E698 cases are reused as finite arithmetic questions, not blind data.
Two uniform cases lengths64/4,096 independently check maximum(1/4)^(n+1), unique
unspaced rendering, complete count and cuts. Two nonuniform timing cases use
fixed seed703 synthetic training and cyclicABCDE texts lengths64/256; all
maximum/count/witness fields agree across all three calculations.

Local single-call times are about0.0045s/full versus0.0016s/adapter at64letters,
and0.0739s/full versus0.0104s/adapter at256. These fixed probes are not a
benchmark or a prediction of actual-source runtime. Saved-output audit rebuilds
the synthetic model counts and checks parity without rerunning timing claims.

Qualification,
independent audit,
fixed timing records.
All cases, original answers, backwards results and tie witnesses are retained.

All guards physically clean. No actual-source training/reading, native/protected
text, key search, data acquisition, GPU, Azure, image, contact, publication or
reset. A probability maximum remains a model preference, not a translation.
