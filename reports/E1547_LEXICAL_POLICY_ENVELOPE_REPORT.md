_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1547 — adding the existing lexical partition does not remove the repeat obstruction

6November2026,cycle96block3. **GROUP_ROBUST_FOUR_PROFILE_REPEAT_OBSTRUCTION,AUDIT_PASS.**
Freeze7424ed73cf5341a317baadd9bf3425fbd1cefc6c; maximumauditdifference1.686e-11.

## Plain-language account

**Question.** Does the repeat shortfall depend on representing style through
productive spelling, rather than associations of complete known words?
**Approach.** Add the existing whole-word lexical partition to the same common
word distribution Q. Allow a policy to choose freely between all four fixed
profiles at every word after seeing the past and current q bit. Give the first
word. Use the largest conditional seen-word probability as a generous ceiling.
**Finding.** Adding the lexical components lifts the ceiling, but leaves gaps
of12.83 ZL and13.84 IT repeat events per1,000targets. Both group-sensitivity
lower bounds exceed the frozen two-event margin. The robust constraint survives.
**Why it matters.** The obstruction is not removed by this existing alternative
partition of Q or by arbitrary history-dependent choices among its components.
The overall word distribution Q itself remains an important unresolved choice.
**Limitations.** This does not cover all partitions or other word distributions,
prove direct copying, or establish a language or meaning. Policies can remember
past identities when choosing profiles/q; their subsequent spelling draw is
restricted. Adaptive TRAIN, related transcriptions and fixed-fit group resampling
do not provide a calibrated stochastic rejection probability or pristine test.
**Next.** Freeze the unchanged four-profile envelope on the authorized reused
groups. Then prioritize a distinct question about the common marginal word
law, after checking completed baselines, rather than another profile/strength
menu. No certified intermediate breakthrough is claimed.

## Frozen results and original observation preservation

Equal-group events per1,000original later-tail targets. First retained word and
current q supplied; length/final sign/restofword predicted. One repeat event
per target, regardless of how many earlier copies exist. All cases retained.

| Witness | Observed | GLYPH upper | LEXICAL upper | UNION upper | UNION gap [95% sensitivity] | Negative groups |
| --- | --- | --- | --- | --- | --- | --- |
| ZL |33.752051|19.106792|20.365135|20.925639|12.826412 [4.274944,22.533329]|15/43|
| IT |36.968395|21.424388|22.618531|23.127320|13.841075 [7.451741,20.180735]|13/45|

Original175/472events,4318/11101targets,682/1575lines5000/12676tailwords43/45groups.
UNIONmax is at every target, so its summed upper can exceed both individual
families. It is not a newly estimated posterior or fitted policy. The original
GLYPH point gaps reproduce E1545 exactly at printed precision:14.645259436921982/
15.544006925473047, within1e-8 as required. New resampling seeds need not recover
the old intervals. LEXICAL gaps13.386916/14.349864 are descriptive; they do not
replace the primary UNION result. Original MSword1 decoded UNUSED.

## Probability construction and model-version honesty

Q=pi B_A+(1-pi)B_B is unchanged. The original E1491producer's stored unseen_gate
is interpreted as its EXACTbinary rational g0, with the original rational
known-word odds r=(2cA+1)/(2cB+1). Set g_A=r*g0/(1-g0+r*g0),g_B=1-g_A,
with r=1 outside the complete original class vocabulary. Joint masses Q(w)g_z(w)
sum exactly toQ. Normalizing each class by its actual massM_z supplies proper
word laws whose M_z-prior mixture is exactlyQ. This is a prospective exact
stored-gate realization, not bitwise reproduction or recalibration of E1491's
transcendental code. No native root fit, vocabulary selection or strength change.

For current q, class massesM_z cancel. Known-vocabulary joint masses plus the
analytic remainingQ_q mass give certified q denominators. No infinite lexicon
is enumerated/truncated. The raw subtraction interval and its mathematical
[0,Q_q]intersection are both preserved. Actual remainingQ_q lower bounds are
at least.055481ZL/.041594IT, far above zero. Maximum class-mass interval widths
1.838e-13/4.260e-13; all endpoints of realized classA masses lie within
9.226e-14/2.142e-13 of the original targetpi. This tiny difference is recorded,
not silently set to zero. The max-policy calculation never uses M_z as a policy
weight; originalpi is still used to defineQ.

Components in each fixed family can recombineQ. Arbitrary history-dependent
policies choosing among them do NOT have matched unconditional word marginals
at every position; the protocol explicitly permits that larger family. It still
cannot exceed maxconditional mass of the unique seen-word set at a target.
DifferentQ, other components, identity-dependent future selection and extent/
position/transcription effects remain outside. No inference selects a historical
memory process from this bounded mathematical obstruction.

## Qualification, sources and closure

Owned72exact normalizer enclosures/1512finite-prefix mixture cases verify proper
partition/commonQ, known/outside/complete vocabularies and zero/complete seen
sets. Full2257inventedline producer22.993s108MB/auditor24.518s169MB, about21.67MB
decoded output each, max2.502e-12. Role/digest/union/JSON/group checks pass.
Producer incremental versus auditor independent pairwise seen-set/normalizer
sums preserve conservative arithmetic. Sourcepayload0 during qualification.

Nativeproducer19.746968s/198238208bytes sampled peak; auditor20.692441s/
196132864bytes. Eight NEWTRAINpasses CLOSED: both original E1165frames, phase
E1533fitmetadata and SAMEcanonicalE1491producer lexicalcertificate perphase.
All original membership/prior/common/class digest checks match exactly. E1491
auditor's historical SHA lookup retained UNUSED, no auditor payload pass. Other
remain closed. No annotation/raw/image/protected/external/quarantined E1538body.
ProducerSHAef2f4d9c9413ec92612f2890503776db6e9e57d8b8dbec516a40bfc6433ad099;
auditorSHA667ac4ad8f6c14aa7208510fbbaa19132d50977af010660256d3696a59c70974.
IDs/counts/indices exact, certified numeric endpoints/normalized fractions agree
<=1.686e-11<1e-8. Software agreement is not independent historical evidence.

E1491/1536/1537prior comparisons and E1493override failure remain unchanged.
No q/length/feature/g0/vocabulary/cohort/gate/model/p-value rescue is selected.
