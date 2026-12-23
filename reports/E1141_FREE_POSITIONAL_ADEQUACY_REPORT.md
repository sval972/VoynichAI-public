# E1141 — The stronger free generator misses first-word length excess

31October2026 cycle9block2. COMPLETE/POSITIONAL_CRITERION_NOT_MET;
independent original-row/count/random/permutation/rational-statistic audit PASS.

## Plain-language account

**Question.** Does the unchanged stronger local spelling/count model already
produce the known tendency for first words to be longer than interior words,
without an added first-word state? Would random placement of the same generated
words behave differently?

**Approach.** Generate complete fresh lines from the fixed shared-count model.
It chooses its own counts, letters, first words and lengths. Make a paired
comparison by uniformly shuffling the words of each generated line. Keep every
generated word and count exact between the pair. Measure first-word length
minus the mean of that line's interior words, excluding the last word.

**Finding.** Both models produce too little first-word length excess in both
transcriptions. Observed differences are .508ZL/.469IT encoding characters;
the original generator's medians are −.110/−.006. All four observations exceed
their respective fixed upper envelopes and practical-gap margin. The proposed
local-context positional criterion fails.

**Why it matters.** The existing global model has a specific additional failure:
its better complete-text probability and shared word-count calibration do not
reproduce this positional property. Together with the earlier repetition miss,
this gives a sharper joint target for a new production mechanism. E1140's extra
first-word state did not improve prediction either; no successful solution to
this positional problem has been established.

**Limitations.** The first-word pattern is established prior art and an existing
project observation, not newly discovered here. The new result concerns these
explicit models under fresh generation. It does not reject every local rule,
prove special glyphs, identify physical words, or establish language/meaning.
TRAIN adaptation, transcription uncertainty and related witnesses remain. No
certified intermediate breakthrough is claimed.

**Next step.** Close this exact adequacy/placement/endpoint comparison without
adjusting first-word roles, prefixes, budgets or endpoints to rescue it. One
different candidate is whether a small persistent spelling-profile mixture
improves proper joint text prediction, with no target labels supplied. Check
completed latent-class/metadata studies and support first; preserve E007's
failed matched causal gate and confounding. No metadata/source access or model
is authorized by this report alone.

## All frozen positional results

D is first length minus WITHIN-LINE interior mean, excludingLAST. Average lines
equally within eachphysicalgroup, then all43ZL/45ITgroups equally. Units are EVA
encoding codepoints, not established physicalglyphs/phonemes. All39cohorts kept.

|Witness/model|Observed D|Generated median|39-cohort2.5%–97.5% envelope|Flag|
|---|---:|---:|---|---|
|ZL BASE|.507587|−.110280|[−.424595,.122910]|UNDER|
|ZL SYM|.507587|−.015297|[−.301046,.257596]|UNDER|
|IT BASE|.468954|−.006477|[−.245751,.271438]|UNDER|
|IT SYM|.468954|.003070|[−.139412,.191176]|UNDER|

The frozen .10margin is observation-minus-MEDIAN, separately from exceeding
the envelope. Allfour pass that mismatch condition. The BASEnotflagged/SYMunder/
positive-median-difference conjunction fails; neither pooled values nor another
endpoint can rescue it. BASEminusSYM medians are negative, −.094983ZL/−.009547IT.
Observed equal-group meanfirst/interior lengths:5.518374/5.010787ZL and
5.426391/4.957437IT. Everyoriginal2257line identity and group retained; singleton
groups are valid for D. No fulltext likelihood ranking of BASEversusSYM follows.

## Explicit rivals and proper generation

BASEis exactly the qualified E1131SHARED_WORDmodel: oneGamma(2,μ/2) peroriginal
group, perline3+Poisson(sharedλ), then frozenCONTspellingconditionalgeneratedK.
μ and counts/smoothing/context/initialparameters are unchangedotherfold fits.
No actual wordcount, glyphcount, glyphinventory, firstword or lengths are supplied.

SYMuniformlypermutes labelled generatedwordoccurrences, using independent
randomness and preserving eachgeneratedline's completewordbag. Its expectedD
given that bag is exactlyzero by positionsymmetry, including duplicatewords.
This normalized postprocessing defines a proper exchangeableplacementlaw;
it is not a scoreconditionalon the manuscript's suppliedinventory. SYMlikelihood
was not evaluated or replaced with BASE's probability of the shuffledstring.

Wordbag preservation also algebraically preserves any cross-line wordcollision
of a paired realization. We did NOTcompute a new Cendpoint or reinterpret old
cohorts/recurrencefailures. No E1131/E1132closedgeneratedbody was opened. E1140's
negative state model remains closed; it was not generated or retuned here.

## Qualification, independent verification and resources

Eleven source-free checks: seven unchanged generator/count/density tests and
four new exactexchangeability/duplicate/inventory/within-line-mean/groupweight/
signedmargin/jointdecision checks. Reused the original199.400862s source-free
two-generator forecast without rerunning its qualifier; measured additional
4000inventedshuffle/statistic pairs .096124s. Newforecast202.573777s passed750s.

Producer and auditor were frozen before observedD/freshcohorts. Independent
original-row Neumann spelling replay verified sharedGamma/Poisson counts,
all88023BASEstrings and88023SYMstrings,390immutablecheckpoints,88023wordbag/
permutationchecks,2257observedrecords and6864groupstatistics. Independent exact
Fractionline/group lengthaccounting and sortedquantiles/flags agree within
1e−10. Maximum conditionaldensity residual1.137e−13nats/direct6.253e−13;
Neumann<=88iterations. The zero final floating increment is not exactarithmetic
proof; source/math/randomlibrary assumptions remain common.

Production67.342s(log71.66), audit65.206s,20,154,817outputbytes beforefinalmetadata.
900s/phase/128MiBcaps unchanged. Everycohort/source/group/negativecase retained,
no censor, droppedline, redraw, restart, backfill or source/seed/tolerance repair.

## Provenance and exact closure

Protocol experiments/E1141_FREE_POSITIONAL_ADEQUACY_PROTOCOL.md; registration,
qualification/codefreeze and exposure-nonuse receipt underdata/metadata; outputs/
audit/manifest results/E1141. Only existing checksum-bound E1122derivedTRAIN
originals, E1124model snapshots and E1128fit/kernel metadata; no newfit.
E002's authored definition was read, but its oldaggregate/historicalcode/cache
was not recovered. E960historicalexecution limitation is unchanged. This new
equal-group freeprediction test is not the oldE002lineweighted permutation test.

No raw/private/protectedVAL/FINAL/providerTEST/STA/image/retrieval/E1135VALfeatures.
Exactgenerationlaw/seeds/first-interiorstatistic/weight/margin/wordplacement
comparison CLOSED. No lastendpoint, subset, wordlengthbucket, newprefix/role/
initial/budget/seed or secondary rescue. OldE1139costpark and all count/cache/
physical/protected/failedsource scopes remain. No language/sound/key/translation.
