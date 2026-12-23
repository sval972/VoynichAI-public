# E1138 — A short prefix gives a small gain below the frozen margin

31October2026 cycle8block4. COMPLETE/PREFIX_CRITERION_NOT_MET;
independent exact-factor/source/group/bootstrap audit PASS.

## Plain-language account

**Question.** Can the opening two words help predict later letter content on
the same line, rather than supplying the target's own local counts as in E1137?

**Approach.** Supply the first two words and their following space. Predict
everything after them, including all later letters, spaces and the line ending.
Compare unchanged global spelling rows with one fixed update derived only from
the prefix. That update changes conditional letter choices; at each context,
space and end-of-line probabilities remain exactly the global model's values.
The update stays frozen throughout the target suffix.

**Finding.** Both transcriptions give small positive gains, with positive fixed
TRAIN resampling ranges. But the means, .009001 and .007742 bits per remaining
glyph, are BELOW the registered .01 practical margin. The criterion therefore
fails. Neither the sign nor the positive ranges can rescue that failed margin.

**Why it matters.** The strong local information supplied by E1137 has not been
turned into a qualifying predictive gain by this short-prefix rule. There is a
small transferable signal under this version, but its size and the negative
groups remain explicit. No concentration, prefix length or update search follows.

**Limitations.** This is one prefix-only predictor at inherited concentration20,
not a rejection of all local composition, longer memory, copying or language.
The first two words are given, so this is a continuation forecast rather than a
complete free text model. The update shares the global model's typed alphabet,
contexts and transcription uncertainty. Adaptive TRAIN use and related witnesses
limit independence and novelty. No meanings, sounds, physical words, historical
mechanism or certified intermediate breakthrough is established.

**Next step.** Separate the remaining amount-versus-content uncertainty: E1132
supplied word counts but generated line lengths, whereas E1136 supplied all
ordered glyphs and therefore their lengths. A finite conditional comparison
given BOTH total glyph count and word count could tell whether length
calibration alone removes the earlier recurrence shortfall. Check completed
work and qualify the frozen conditional sampler before native use; do not
retune this failed prefix version.

## Registered results

Equal original physical-group mean gain, bits per original suffixglyph. Full
suffix probability includes all futureSPACE/EOS; their per-context gains are
exactlyzero. Brackets are fixed2000draw whole-group TRAIN resampling ranges,
not independent-source confidence intervals. Everygroup and negativecase kept.

|Witness|Mean gain|2.5%–97.5% range|Pooled gain|Negativegroups|Suffixglyphs|
|---|---:|---|---:|---:|---:|
|ZL|.009001|[.005712,.012630]|.004928|8/43|22258|
|IT|.007742|[.005387,.010389]|.004589|2/45|55831|

Both point means fail strict>.01, despite both lower bounds>0. No pooled,
secondary, alternate-threshold or additional-prefix rescue. All2257lines and
88groups retained. Prefix parameters depend solely on the firsttwo complete
words plus secondSPACE, with no targetwordcounts/glyphinventory/length/template.

## Proper continuation law and controls

For each original order2context, preserve GLOBALglyph mass g, SPACE andEOS.
Update conditionalglyph distribution using (20*pGlyph+prefixglyphcounts)/
(20+prefixglyphtotal). PrefixSPACEevents supply context but are not update counts.
No target observations update any parameter. Everyrow exactlynormalized and
positive in Fraction arithmetic; unsupportedSPACE/EOSafterSPACE remain absent.
Unchanged finite-context EOS hazards preserve eventual absorption.

The prefix ends at the earliest observed history ensuring the shared>=3word
eligibility. Given that history, a nextglyph is required, so no extra selection
normalizer is needed. Initialfactor/prefixdensity are explicitlyunscored givens,
common to both forecasts. These results are not old complete-line/count scores.

Six scientific checks passed before native, covering exact row/class-mass
identities, target noninput/frozenprefix, independent occurrence-list formula,
prefix/full/suffix telescoping, finite-state suffix mass/tailbound, bad support,
opposed predictive fixtures, weighting and frozen decision. Producer reuses
qualified FrozenRows; auditor reuses independently checked originalLineOracle,
recounts prior-prefix occurrences, computes an algebraically separate exactrow
formula and independently reconstructs all paired draws/quantiles.

All2257source/prefix identities,93508futureevent factors/normalizations,88group
scores and4000resamples audited. Event/line residuals0 at reported floating
precision; originalfull=prefix+suffix maximum2.843e-14nats. Source/parser/library
assumptions remain shared; software agreement is not an independent reading.

## Provenance, resources and closure

Protocol experiments/E1138_PREFIX_GLYPH_TRANSFER_PROTOCOL.md; preregistration,
pre-nativecodefreeze and exposure-nonuse receipt underdata/metadata; sealed
outputs/audit results/E1138. Only existing derivedTRAIN E1122originals and
E1124excluded-fold snapshots/evaluations, completedreports forpremise. No fit,
raw transcription, image, retrieval, protectedVAL/FINAL/providerTEST/STA or
E1135VALinput/featuredesign. Source identities and separatewitnesses unchanged.

Production74.218s(log93.67 including final output hashing), audit62.384s,
6,151,496output bytes beforefinalmetadata. The expectedunder1min was exceeded,
but900s/phase and32MiBcaps stayed unchanged. Everyline checkpoint retained,
no nativecensor/drop/restart/backfill/model/source/seed/tolerance repair.

Exact two-word-prefix/concentration20/glyph-only/frozen-update/score scope CLOSED.
No prefixlength, concentration, context, reset, endpoint or suffixupdate rescue.
E1129count, E1133cache, E1137conditional and allprotected/source closures stand.
