_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1545 — repetition exceeds the envelope even with arbitrary starts and profile policies

6November2026,cycle96block1. **GROUP_SENSITIVITY_ROBUST_SEQUENTIAL_OBSTRUCTION,AUDIT_PASS.**
Freeze460165b06be3e648a6f623cab1c43a21220fc5bf; maximumauditdifference1.493e-14.

## Plain-language account

**Question.** Does the repetition deficit disappear if the model receives the
first scored word and each later word's q-start bit, and may switch spelling
profiles however it likes from the past?
**Approach.** At each later word, calculate the greatest probability either
fixed profile gives to the set of previously seen words with that q bit. Any
mixture or history-dependent choice between these profiles stays below that
ceiling. Count whether the actual word repeats anything earlier, once per word.
**Finding.** Observed repetition exceeds this deliberately generous envelope
by14.65 ZL and15.54 IT events per1,000targets. Both whole-group sensitivity
ranges stay above the frozen two-event margin. The registered robust criterion
passes, unlike the earlier unconditional pair-bound sensitivity criteria.
**Why it matters.** This constraint no longer needs a stationary starting-word
distribution, fixed profile prevalence, common profile throughout a line or a
particular ending-to-beginning rule. These freedoms alone do not meet this
conditional repeat requirement at the original spelling profiles.
**Limitations.** The profiles themselves remain fixed. Different complete-word
probabilities, identity-based selection or position rules, word-length selection
and transcription could change the result. q is supplied, not predicted. This
is adaptively reused TRAIN and descriptive group sensitivity, not a calibrated
stochastic rejection probability, historical explanation or accepted reading.
**Next.** Freeze the unchanged envelope for the existing full-TRAIN parameters
and exact standing seventeen-group reused-validation scope. No model or cue
refinement is selected. No certified intermediate breakthrough yet: novelty,
independence and manuscript interpretation standards are additional requirements.

## Complete primary result

Equal physical-group events per1,000ORIGINAL later-tail targets. R_t is one if
the complete current word matches ANY earlier tail word, otherwise zero. A third
copy counts one event, not two pairs. These units differ from E1539/E1543/E1544
unordered-pair rates; their gap magnitudes must not be directly compared.

| Witness | Observed rate | Conservative expected-event upper | Gap [95% group sensitivity] | Negative groups |
| --- | --- | --- | --- | --- |
| ZL |33.752051|19.106792|14.645259 [6.065258,23.980803]|14/43|
| IT |36.968395|21.424388|15.544007 [8.960302,22.030946]|10/45|

ZL175observedevents versus98.743450sumupper across4318targets; IT472 versus
265.704785 across11101targets. These pooled counts are transparent diagnostics,
not a replacement for equal-group measurement. All682/1575lines5000/12676tail
words43/45groups remain, including negative/zero groups and two-word tails.
Original manuscript word1 is decoded UNUSED; the first retained word, normally
word2, is given. No rare form, negative group or first retained target was removed.

## What the family bound proves and does not prove

For history H and current q bit h, form the UNIQUE set S_h of earlier words
with h. For each fixed component B_z,

 p_z=sum_(w in S_h) B_z(w)/P_Bz(q=h).

For ANYhistory-dependent posterior/profile policy, P(R_t=1|H,h) is a mixture
of the p_z and is<=max_z p_z. A q-channel law can depend arbitrarily on history;
after q and class selection the complete word must still follow B_z(w|q).
Thus both coherent signed boundary schedules and far less constrained q policies
are included. Arbitrary initial words and class changes are allowed. The old
prior was verified for source identity but is UNUSED in this maximum.

No target interior, final sign or length enters the ceiling. Those quantities
remain predictions. After the bound is recorded, the target's repeat event is
counted and any new word is added to history. Full input was decoded once;
future target elsewhere. Other-fold fits exclude the entire query fold and
their count/class digests match the original frozen identities exactly.

This is a finite seen-set probability calculation over proper infinite-word
laws. Every unseen word belongs to the complementary event; no infinite
vocabulary is truncated or renormalized. Word probabilities are exact products
of original rational initial/continuation/EOS factors. Their outward enclosures,
unique-word sums, division and conservative group gaps preserve the ceiling.
Identity-memory controls can exceed it, but earlier copying/depletion models
remain failures. Different B or lexical-profile partitions may also explain
additional recurrence; the result does not uniquely demand copying or memory.

The native family assumes the fixed suppliedN conditional task and no
identity-conditioned future selection. Arbitrary extent selection affecting
B_z(w|q) remains outside; this is not a repair or rejection of E1540's unassessed
budget family. Original uncertainty, related witnesses and repeated adaptive
design exposure remain. Whole-group resampling holds fits fixed and does not
cover all model-estimation or representation uncertainty. A random realization
can exceed a model mean; no formal p/e-value or family-wide language claim.

## Prior art, verification and closure

E1206/08fixed-lag unconditional deficits, E1207fixed immediate copying,
E1210/11shared-recurring-word and fixed-lag prefix forecasts, E179–188caches,
E1483copyingwithinprofiles and E1533depletion are retained precursors. This is
not a first-prefix/first-cache or generic new recurrence observation. The added
constraint is the maximal fixed-profile conditional envelope with the listed
freedoms; no old lag/rate/reference experiment was rerun or reclassified.

Owned672exact prefix/mixture cases; exact word-factor products; current-target
body isolation; unique-set/one-event counts; wrong-role refusal; full2257line
invented projection/group/JSON path PASS. Producer21.449s95.2MB andauditor21.938s
144.5MB, about19.74MBdecoded output each. Maxowned3.553e-13. Sourcepayload0.
Producer incremental unique masses versus auditor independently resummed seen
sets; exact observations/IDs/drawindices and numeric envelopes agree.

Nativeproducer12.308983s/167788544bytes sampled peak; auditor12.615650s/
165572608bytes, within120s/512MiB. Six NEWderived/owned TRAIN passes CLOSED,
two original E1165frames and phase E1533fitcontainer perphase. Only original fit
memberships/count/class digests/prior used; other scores/generation/depletion
fields decoded UNUSED. No annotation/raw/image/protected/external/quarantined
ProducerSHA e67c079100dfede56ac532e4654c55d4b86e51ee9d96cef63f0c2f84f90374ae;
auditorSHA d7f84c439b3c4b8db03000b830064f52faf12a7fff8ea5bfc67e1daceb6f592f.
Original failures, closed scopes and separate witnesses remain unchanged.
