# E1142 — A persistent spelling profile earns joint predictive gain

31October2026 cycle9block3. COMPLETE/PERSISTENT_PROFILE_PREDICTIVE_ADVANTAGE;
independent metadata/source/component/density/mixture/bootstrap audit PASS.

## Plain-language account

**Question.** Does a model predict the text better by keeping one spelling
profile for an entire physical leaf, rather than using one global profile or
redrawing a profile independently for every line?

**Approach.** Use existing Currier A/B annotations to estimate two spelling
profiles from other training leaves. Hide the evaluated leaf's class and pay
the probability cost of considering both possibilities. Compare a profile kept
for the leaf with profiles redrawn line by line. Both use exactly the same
single-line probabilities and the same stronger shared word-count law.

**Finding.** The persistent profile wins both registered comparisons in both
transcriptions. It gains .081866ZL/.101152IT bits per original encoding glyph
over the previous global spelling baseline, and .013941/.014178 over independent
line profiles. All four fixed TRAIN resampling ranges are positive and pass
their frozen practical margins. Negative leaves remain in the results.

**Why it matters.** Persistence improves joint prediction even when individual
line marginals are identical. This locates an additional dependency missing from
the previous model: spelling evidence from one line helps predict other lines
of the same leaf through a shared latent profile. It is a discriminating result
between explicit mathematical mechanisms, not merely a selected high score.

**Limitations.** Currier categories and between-leaf variation are established
prior knowledge. The experiment does not establish a new language, two actual
languages, a writing hand, a topic, or a historical cause. These factors and
annotation conventions remain confounded. The fitting labels inform estimation;
the evaluated label is not supplied. This is adaptive TRAIN prediction on
related transcriptions, not pristine confirmation. Better likelihood also does
not prove that generated text has the required repetition or positional forms.
No sound, meaning, translated passage or certified intermediate breakthrough
is claimed.

**Next step.** Freeze these fitted models and test complete free generations
jointly for exact word recurrence and first-minus-interior word length. Compare
profile persistence with independent line profiles, without new fitting or
metadata access. Those checks can establish whether this predictive improvement
addresses the specific failures retained in E1131/E1141.

## All registered predictive results

Equal physical-group mean gains, bits/originalglyph. Brackets are fixed2000draw
paired whole-group TRAIN resampling ranges, not independent-source confidence
intervals. GROUP/IID share exactly the same one-line marginals; GLOBAL is the
unchanged stronger E1129shared-count/globalspelling complete-group baseline.

|Witness/contrast|Mean|2.5%–97.5% range|Pooled|Negativegroups|
|---|---:|---|---:|---:|
|ZL GROUPoverGLOBAL|.081866|[.050297,.113440]|.025745|10/43|
|ZL GROUPoverIID|.013941|[.006744,.019583]|.017953|5/43|
|ZL IIDoverGLOBAL|.067925|[.039847,.097590]|.007792|16/43|
|IT GROUPoverGLOBAL|.101152|[.069974,.133430]|.033166|11/45|
|IT GROUPoverIID|.014178|[.009520,.018406]|.016471|5/45|
|IT IIDoverGLOBAL|.086974|[.056799,.117667]|.016695|12/45|

Primary requires GROUPoverGLOBAL>.01 and GROUPoverIID>.005, both lower>0 in
BOTHwitnesses; all pass. IIDoverGLOBAL is descriptive. All88groups/2257lines/
102205encodingglyphs remain. The two singleton groups have exactGROUP=IID
identity and remain in every relevant denominator. No class-known evaluation
subset, pooled rescue, alternate annotation or posterior accuracy criterion.

## Proper law and what differs

For each fitting partition, reconstruct the old GLOBAL count snapshot exactly.
Keep its order0/order1backoff,20strength and alphabet. A/Bprofiles use only
class-labeled fittinggroups' order2 event counts, including initials andEOS.
Unclassified fittinggroups remain in the common globalbackoff/baseline. Their
events are not silently assigned to either profile. Hierarchical snapshot
totals explicitly distinguish common lower-order data from subset order2data.

Each profile's complete line probability is normalized givenK using its own
word-count mass. The SAME old sharedGammaWORDjointcount density is then added
to all rivals. K is an outcome charged by that density, not free targetslots.
Allletters, wordlengths, firstwords, spaces and lineends are predicted. No
actual evaluated A/B label enters any probability.

Priorπ_A=(knownfittingAphysicalgroups+1)/(knownfittingA+Bphysicalgroups+2).
GROUP integrates one class over all lines; IID integrates a fresh class perline.
Neither substitutes a best class or fits a target-specific parameter. The
auditor independently reconstructs equivalent before-update mixture forecasts.
Both final joint laws are exchangeable in line order: the result concerns
coherence, not composition chronology or adjacency.

## Metadata support, identity and exact pass closure

Sourcehistory lookup of knownmetadataSHA returned UNKNOWN_IN_INDEX_COVERAGE;
manual E007report/protocol/schema review supplied its established identity and
prior TRAIN exposure. No first-use/pristine/independence inference from that miss.
Current compressedartifactSHA matches E007's recorded artifact, and E007/E030
bind the same processedloci/split versions. Those bodies were not opened.
Selected per-record rawsourceSHA and literal source/locus/page/group/fold joins
all matched the existing derivedTRAIN lineage. No old raw parser/historicalblob
or E002aggregate recovery occurred; historicalexecution limits remain.

Each of producer and auditor decoded ALL11039metadata records exactlyonce:
CD914/FG1862/GC2799 countedandunused; IT2647/ZL2817 projected,5464selectedrecords.
Only identities and raw/effectiveL/code/state/origin were projected. Unused
metadata fields were decoded as JSON, not claimed byte-selective access.
Original metadata and rawsource checksums remain in the exposure receipt.

A group is a teacher only if ALL its metadata records have one knownAorB value;
unknown/mixed/unset/undocumented remain unknown. Fittingreadiness passed every
fold: ZLA17–22/B11–13groups; ITA18–24/B11–14, eachclass spanning all4otherfolds.
This is NOT a passing E007matchedH/L/Icausal comparison. Its original0/480failed
gate and allconfounding remain; no hand/section mixture search was performed.

New source scope2/2decompressionpasses CONSUMED/CLOSED, remaining0. Binarychecksum
verification reads are separate from the two semantic/decompressionpasses.
Do not reopen the originalmetadata source or add label features; follow-up may
use the already frozen model parameters/priors under a new registered study.

## Verification and resources

Twelve source-free scientific checks passed: seven reused wordprobability/
count/sampler checks plus five profile/source/marginal/integration controls.
They cover source-version mismatch, strict joins/unknowns/minimum support,
target-label noninput, commonbackoff/c2accounting, independent componentfits,
finite all-sequence mixture normalization, singletonidentity, label symmetry,
before-update integration and opposed predictive/strict-conjunction fixtures.

Independent audit verified11039metadata records,5464projections,2257eligible
identityjoins,20componentfits,239762event factors,88propergroup densities,
2257one-linemarginal checks,2singletonidentities and4000pairedresamples/
12000contrasted values. Maximum event residual0 at reported floatingprecision,
countlog2.665e−15nats, groupdensity1.819e−12. Neumann<=101iterations; zero final
floatingincrement is not exact-arithmetic proof. Common source/math/library
definitions remain, not independent paleographic or historical review.

Source-free forecasts28.867sproducer/20.784sauditor passed750sgates. Actual
production42.458s(log61.39), audit23.629s,9,289,727outputbytes beforefinalmetadata.
900s/phase/32MiBcaps unchanged. Allline/fold/group/sourcepass checkpoints kept,
no censor, partial, droppedcase, redraw, restart or source/model/label/tolerance
repair. Runtime includes additional actualsource/fit/I/Owork absent toyforecast.

Protocol experiments/E1142_PERSISTENT_SPELLING_PROFILE_PROTOCOL.md; registration,
qualification/codefreeze/sourceexposure underdata/metadata; outputs/audit/manifest
results/E1142. No raw/private/processedcorpus/protectedVAL/FINAL/providerTEST/STA/
image/retrieval/E1135VALinputs orfeaturedesign. Oldsources/partials/closures stand.

ExactLteacher/c2subset/commonbackoff/20/prior/GROUPvsIID/fullscore grid CLOSED.
No hand/section/extra-class/EM/strength/label/subset/menu rescue. No free-generation
adequacy or decipherment claim from this positive score. Certification would
need novelty assessment, stronger independent confirmation and review.
