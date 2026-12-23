# E1132 — Recurrence shortfall persists with observed counts supplied

31October2026 cycle7block2. COMPLETE/SAME_DIRECTION_MISMATCH_UNDER; independent
complete replay PASS. This is explicitly count-given, NOT free complete generation.

## Plain-language account

**Question.** Were the previous generators' word-recurrence failures merely a
consequence of producing the wrong number of words on each line?

**Approach.** Supply every original line's word count, then generate its letters,
complete spellings, lengths and first words using the same frozen conditional
spelling model. The two prior extent models become the same conditional model
under this control. Keep each group's possible cross-line word pairs exactly
fixed and compare39generated cohorts per transcription witness.

**Finding.** The model still produces too few exact word matches across lines in
both witnesses. Generated median rates are4.662ZL/4.363IT per thousand pairs;
observed7.610/7.160. Both observations exceed the fixed upper cohort envelopes
and the registered observed-minus-median margin. The independent audit verified
every supplied count, generated spelling, random stream and denominator.

**Why it matters.** Residual word-count calibration alone cannot explain this
conditional failure of the frozen spelling law. The issue persists when the
actual counts and pair opportunities are held. This is a stronger, specific
constraint on that model, not identification of the manuscript's mechanism.

**Limitations.** Glyph length still differs slightly, group-specific content and
transcription conventions remain unresolved, and the witnesses share a manuscript.
Other mechanisms can couple spelling and counts differently. This supplied-count
experiment neither fixes the earlier free generators nor excludes all count
models. No lexical meaning, copying history, language, sound or certified
intermediate breakthrough is established.

**Next step.** Check completed group-content, copying and conditional-spelling
studies before choosing at most one mechanism contrast. Prefer a proper predictive
test that changes an explanation of recurrence; avoid retuning the closed seed,
count, context or empirical-word mixture grids. Physical/meaning evidence remains
complementary under its own source and closure gates.

## Registered contrast and all results

For either integrated extent law, P(lines|Kvector)=product CONT(line_i|K_i), since
the complete joint count probability cancels. SharedGamma posterior does not
change spelling once each K_i is supplied. Source-free finite enumeration verified
this cancellation over64three-line count vectors and all8binary spelling choices
per vector. Thus one conditional model, with no new fitted parameters or Gamma
draws. Actual glyphs/words/prefix/length never enter the sampler; Kexplicitlydoes.

|View|Observed collision/1000|Generated median|39cohort2.5%–97.5% envelope|Flag|
|---|---:|---:|---:|---|
|ZL|7.610|4.662|3.722–6.321|UNDER|
|IT|7.160|4.363|3.878–4.782|UNDER|

Collision averages equally over42ZL/44ITgroups having>=2original lines. Singleton
group1each retained Cundefined/allsecondarycounts. All39cohorts and groupcases
retained. Everygroup's linecount, totalwords and allcrosslinepair denominator
exactly match observed in every cohort(3432checks). The .001margin compares
observed with median, not distance beyond envelope. No significance/independent
source claim or secondary adequacy rescue.

Group-balanced mean words exactly7.498941ZL/8.267360IT in observed and ALLcohorts,
by conditioning. Generated mean glyph medians39.210/42.156 versus37.984/41.152;
Rmedians .151620/.228781 versus .198072/.275753. These descriptive differences
do not identify a cause. In particular no unregistered length adjustment, alternate
segmentation, word filter or new cohort was used.

## Reproducibility, scope and closure

Prospective protocol experiments/E1132_COUNT_GIVEN_RECURRENCE_PROTOCOL.md and
registration data/metadata/E1132_preregistration.json. Unchanged E1131sampler/
independent backward-Neumann oracle,7inherited+3newscientificchecks beforefreeze.
OriginalderivedTRAINstreams/cuts/identities separatewitnesses, old E1124snapshots
and E1128metadata, no raw/protected/source/image access or newfit.

88023conditional lines/390immutablecohort checkpoints,3432groupstatistics and
3432exactdenominator checks audited. Production56.819s(exit60.69), audit59.741s,
5.13MBproduction outputs beforefreeze, original900sphase/128MiBcaps respected.
No censor/drop/restart/seed/model/tolerance/source repair. Maximum production
conditional-density residual2.558e−13nats, transition1.666e−15; independenttrace
1.137e−13/directprobability2.274e−13. NumPy2.3.2/Python3.13.15, sameplatform exact
RNGstate/string replay. Numerical/library/source-definition sharing limits audit
independence; it does not certify physical words or exact infinite arithmetic.

Exact count-given model/seed/observable scope CLOSED. E1131free cohorts and earlier
negative results unchanged; no protected authority or source budget expanded.
Latest measured accountweekly2%used=98%remaining, secondarynull; Goal ACTIVE.
