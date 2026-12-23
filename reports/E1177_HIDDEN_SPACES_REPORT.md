# E1177 — Context-profile advantage survives hiding every query space

1 November2026, cycle20block4. CONTEXT_ADVANTAGE_WITH_HIDDEN_SPACES; audit PASS.

## Plain-language account

**Question.** Does an established spelling model still beat its simpler rival
when we hide every individual space in the line being predicted?

**Approach.** Keep the two previously fitted models unchanged. Give each the
complete sequence of typed letters and the line's original word count, but no
individual word boundaries or word lengths. Add the probabilities of every
legal way to place that many spaces. Keep all original lines and leaves.
One model allows each persistent spelling profile to vary by recent context;
the rival uses optimized constant letter biases on the common local rules.

**Finding.** The context-profile model gains about0.0472bits per typed letter
in ZL and0.0613in IT. Both fixed-fit leaf-resampling ranges are above zero and
both means exceed the frozen0.005margin. Ten leaves in each view favor the
rival; none was removed. Independent forward/reverse calculations agree.

**Why it matters.** This particular predictive advantage does not require
supplying the query line's exact internal space positions. It therefore cannot
be described merely as a scoring benefit from receiving those positions.
The result adds a bounded representation constraint to the earlier positive
model comparison; it does not tell us which historical process produced it.

**Limitations.** Original word counts are still supplied. Models were trained
using annotated spaces, and the typed letter sequences themselves may encode
editorial conventions. The test does not prove annotation independence, true
letters/words, a context-specific physical cause, a language, or a decoded
passage. These are adaptively reused TRAIN leaves and related transcriptions.
The fixed rival is only one optimized composition model, not every alternative.
No prior-art/independent-confirmation standard for a certified intermediate
breakthrough is met here. This is verifiable intermediate model discrimination.

**Next step.** Assess a compatible stronger observation projection: also keep
the entire first word unobserved, then hide all spaces in the remaining record.
That target can be formed from the already authorized two reused-VAL ledgers
without expanding their boundary. First freeze/qualify and test it on TRAIN;
only a justified frozen transport may use the standing grant. This is a different
observation record, not a regraded E1177score or an automatic protected opening.

## Complete registered result

FULLminusEMISSION, bits/original observed EVA letter, equal physical-leaf mean.
2000paired whole-leaf fixed-fit resamples/view, PCG64seeds1177000/1, linear
2.5/97.5quantiles. Ranges omit fitting, adaptation, transcription and source
uncertainty; they are not population confidence intervals. Pooled values are
descriptive and cannot replace the equal-leaf criterion.

|Witness|Equal-leaf mean|Fixed-fit range|Pooled|Negative leaves|
|---|---:|---|---:|---:|
|ZL_EVA|0.047200|[0.027168, 0.067963]|0.015730|10/43|
|IT_EVA|0.061289|[0.042810, 0.080347]|0.020035|10/45|

Both>.005ANDlower>0requirements pass. ZL29673letters/5682words/682lines/43groups;
IT72532/14251/1575/45. All2257lines/19933words/102205letters/88groups retained,
including every first and last letter, short word, unfamiliar form and negative
leaf. Different visible records need not have the same score magnitude; this
does not rank spaced versus unspaced representations as historical truth.

## Exact marginal likelihood

For unchanged raw causal model q_Mc and original count normalizer P_Mc(K):

    L_Mc(G|K) = sum_{|S|=K-1} q_Mc(render(G,S)) / P_Mc(K).

The sum includes every nonempty-word spacing exactly once, with firstglyph and
EOS paid. No best mask, beam, sampled mask, original cuts, original word lengths
or normalization restricted to this single G. The model predicts the variable
length letter record; K remains supplied. An unchanged common word-count law
could be charged to both rivals and cancels from their contrast.

Component line logs sum within each original leaf; one frozen class prior mixes
A/B once per leaf. Each rival's before-update class filters telescope to the
same joint mixture. Target class labels are never supplied. No profile, bias,
prior, normalizer, table or teacher was fitted or modified. Training boundaries
remain part of the old parameter provenance.

The producer uses a forward polynomial over consumed letters, space count and
previous gap state. The independent auditor uses exact-rational original row
oracles and a reverse remaining-space polynomial. Both check79,732final count
coefficients,9028component line likelihoods, all4514line forecasts/filters,
176leaf mixture scores and4000paired draws. Tolerances1e−9nats/line coefficient,
1e−8leaf/telescope,1e−10bits/glyph resampling; all decisions agree. Original cached
P(K)was authenticated/reused, not independently re-estimated in this new study.
Seven scientific tests include exhaustive tiny glyph/mask sums and complete
finite-law normalization, analytic count control, original-mask invariance,
rational prior/schema, multiple-line class filtering, ownership/onepass guards
and strict direction/margin boundaries.

## Provenance, resources and closure

Freeze4c44c4f4a8 preceded native source access. Full-owned2257line19933word88group
qualification exercised all25letters/K64/wordlength64;75.699/213.831seconds,
forecasts158.549/365.746<750, projected21.722MB below128MiB. Native producer
27.686seconds; auditor29.409. Each read/hash/decode3named derived TRAINfiles once,
1,983,865decoded bytes/phase: E1151parameter bundle and separate E1165frames.
New6passes consumed/closed, remaining0. No nested historical binding traversal,
original corpus/metadata/teacher/verifier, protected text, STA, image or network.
Original failures, witnesses, uncertainty and every older scope remain unchanged.

HistoriesUNKNOWN/manual known E1151/1165/E1176reuse; no firstuse/pristine claim.
Full lines, coefficients, component/leaf/filter/bootstrap records under results/
E1177/v1, freeze/audit/closure alongside. Exposure data/metadata/
E1177_exposure_and_closure.json; protocol experiments/E1177_HIDDEN_SPACES_PROTOCOL.md.
No native failure, censor, selective repair, resampling refit or retiming.
Officialweekly14%used=86%remaining/secondaryunavailable; continue the research loop.
