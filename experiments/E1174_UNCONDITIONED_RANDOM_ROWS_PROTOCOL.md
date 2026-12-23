_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1174 — Complete finite random-row writing, with all nonempty lines

31 October2026 cycle18blocks3–5. Prospective staged study before new source
payload hashes/reads, fitted rows, predictive scores or native model cohorts.
Candidate:20261031_CYCLE18_RAW_ROW_CANDIDATE.md. No source scope is activated
until qualified code, pass ledger and this protocol are frozen and committed.

## Question, rivals and boundaries

Can leaf-persistent positive random transition rows predict complete writing
better than fixed rows, fresh rows per line, and common cohort calibration?
Supplied local composition retained tested word/phrase recurrence, but that
does not supply a distribution for composition. This study proposes one such
distribution and charges all first glyphs, later glyphs, spaces and stopping.
No target count, length, prefix, word inventory or class label is given.

GLOBAL uses newly otherfold-fitted fixed raw rows. LINE draws each transition
row independently from Dirichlet(20*p0) once per line; GROUP draws once per
original physical leaf; COHORT draws once per original heldout-fold cohort.
The initial-glyph law is fixed/shared/charged, not reinforced. LINE/GROUP/COHORT
have identical complete ONE-LINE marginals. GROUP/COHORT have identical ENTIRE-
LEAF marginals. Their joint laws differ. This makes COHORT a substantive common-
calibration control, not a refit of query means. No writer/hand/topic attribution.
First glyphs/line membership/opportunity counts are not to be confused: only
the original NUMBER of line opportunities per group is supplied; their strings,
first glyphs, lengths and word counts are predicted and scored.

This is a true stationary all-channel random-row law, including SPACE/EOS.
It is NOT E1169's remaining-word-budget operational urn, uses no Doob kernel,
old Gamma count law or eligibility normalizer, and does not accelerate, shrink
or rerun that parked version. E1138's given-two-word frozen-prefix task stays
closed. It rejected adapting stopping in THAT diagnostic; it did not evaluate
this complete unconditioned law. E179/180/1133word caches and old A/Bprofile
lifetime/calibration studies stay closed. No count-family, profile, class,
prefix-length, alphabet, concentration or reset-menu search. All four rivals
and concentration20 are fixed here. Positive fit is not meaning or a language.

## Finite normalized writing law

Alphabet E005's25basicEVAcodepoints `abcdefghijklmnopqrstuvxyz`, plus SPACE and
EOS as events; START is context only. Charge a first glyph from the fixed
first-glyph distribution, context(START,first). After a glyph, allowed events
are25glyphs/SPACE/EOS. After SPACE, only25glyphs are allowed, preventing empty
words and trailing spaces. The context always retains the lasttwo symbols,
with START only for the first pair. Context resets at each line; a latent row
may persist according to LINE/GROUP/COHORT. All allowed base probabilities positive.

At4096GLYPHS (SPACEdoes not consume glyph budget), forceEOS with probability1
before any further transition. This is part of a NEW finite normalized model,
not a technical censor or change to an old cap. An ordinary EOS before this
limit counts as a row observation; forcedEOS does not update any row. Source
lines beyond4096glyphs fail domain readiness, never get dropped or truncated.
All forced-limit outputs are retained/labeled; their empirical tail rate is
part of the final criterion. Maximum string length8191codepoints. Exhaustive
tiny-support normalization must qualify this convention before source access.
Here “glyph” counts a basic-EVAcodepoint, not an established physical letter.

For each context h independently draw theta_h~Dirichlet(alpha_u=20*p0(u|h)).
Conditional on theta the writer is an ordinary finite raw Markov chain. Integrate
theta over all events in its declared scope. The ordered-event density is the
product of rising factors (20*p0_u)_(count_u)/(20)_(rowtotal), with NO multinomial
coefficient. Multiply charged initial-glyph probabilities for every line. No
query row estimate/MAP fit or dropped length cost. Equivalent causal predictive
row=(20*p0+past_counts)/(20+past_total), scored BEFORE increment. First-glyph
events and forcedEOS do not enter these counters.

Generation uses the exact urn equivalence: draw an integer ticket uniformly
in0..19+past_total; ticket<20 selects from the fixed p0row, otherwise selects
the indexed past observation. Reuse existing exact rational integer-CDF/bisect
helpers with PythonRandom arbitrary-integer draws, avoiding latent-Gamma
underflow and approximate multinomial probabilities. Always record the RNG
convention, including empty-history tickets. Independent audit uses explicit
CDF scanning/history Counters and the same underlying seeded primitive. It is
computational replication, not independent paleography. Rows/state change only
through the declared urn; no added memory, decay or intervention.

## New eligible population and original-source passes

The unconditioned law needs K>=1data. Do not silently divide by old P(K>=3),
pretend that mass is1, or compare unnormalized old/new probabilities. This is
a DIFFERENT population from the old selected K>=3line studies. It cannot be
claimed to beat their strongest word-budget benchmark numerically.

Three exact existing TRAIN-derived sources, one NEWproducer+auditor pass each:

* results/E719/v1/TRAIN_source_rows.jsonl.gz, SHA
  2e80d5f8a2e3cd58b8905b12b94862f2dae89b086c7aae8e3d95910931cd7cdc;
* results/E1165/v1/ZL_EVA/frame.json.gz, SHA
  5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c;
* results/E1165/v1/IT_EVA/frame.json.gz, SHA
  420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b.

Known-SHA histories/manual E719/E741/E1165closures precede registration.
UNKNOWN coverage is not firstuse/independence. Old scopes/passes0unchanged.
Exclusive per-phase/source markers, same compressed read/hash then one decode,
16MiBcompressed/64MiBdecoded/file,1MiBJSONLrecord, six original-source passes.
JSONLobjects contain copied TRAINraw strings/metadata as well as tokens: whole
object JSONdecoding is explicit, not a claim of zero copied raw text exposure.
Features access only the declared metadata/strict-token fields; no original raw
No VAL/FINAL/providerTEST/STA/image/public-example role reassignment.

Require exactly5464original rows,2817ZL/2647IT, unique(source,locus). TRAINsplit/
folio ownership gate BEFORE any body-derived field. Copy every row's original
flags/disposition/source pointer; never discard an uncertainty record.
Projection removes ONLY `fewer_than_3_strict_tokens` from original
line_analysis_exclusions; all other exclusions/uncertainty/linked/drawing/role/
alphabet restrictions remain. Require nonempty unchanged strict_tokens, all
basicEVA, K−1certain boundaries, P0/P1, supported source/alphabet and no original
invalid flag. No rawtext/comment reparse, uncertainty repair or new label role.
Retain original comments/flags as inert provenance, not metadata features.

For K>=3, compare the new projection EXACTLY to the two E1165frames by literal
source/locus, word sequence, page/group/fold/K/glyph counts. Original different
source_index values are separately linked, never silently replaced. Same E005
physical-group folds for all rows/newshort rows. Any mismatch=>
UNASSESSABLE_SOURCE_POLICY; no postdata policy/comment/role repair or backfill.
All old682/1575lines must remain exactly. Readiness BEFOREfit: each view
Report all K1/2line/group counts, including zero, without a minimum: the
unconditional target is defined by its admission policy, and absence of short
lines is itself stopping evidence. This prospective correction preceded all
new source activation/reads; the original unused >=10shortlines/5groups proposal
is preserved with its reason in E1174_prospective_support_amendment.json.
Failure of the remaining source controls parks this exact new population, not
the general model or an invitation to broaden roles/rawsources.

## StageI: projection, fitting and cost without query effects

Freeze tested code/source/pass definitions and local commit BEFORE original
source hashes/reads. Producer and auditor each use their single original passes,
independently project/validate/freeze the all-nonempty frames, and fit five
otherfold models/view. No predictive query scores or native39cohorts yet.

First-glyph distribution: fitting line-initial counts plus1/2 peralphabet.
Raw rows: pooled next-event counts plus1/10 perallowed event; lastglyph counts
back off to that restricted pooled law with strength20; lasttwo counts back off
to lastglyph with strength20. Only fitting groups enter each snapshot. Ordinary
EOS/SPACE charged; no forcedEOS counted. Record all counts, exact rational row
probabilities, initial probabilities, fit/query groups and allowed event topology.
No metadata classes, alphabet learning or hyperparameter fitting. Both source
projection and every fitted count/probability must agree before the model freeze.
All original source bytes remain; no later original-source reread/third hash.

Integers, source identities, probabilities as Fractions and sampling paths are
exact. Independent floating density tolerance1e−7nats/wholecohort,1e−9nats/line;
per-glyph gains/quantiles1e−10bits. Both implementations must produce the same
threshold decisions. These numerical tolerances are far below the practical
margins and do not supply statistical or historical confidence.

Use the NEWfrozen derived frames and parameter bundle under explicit oneproducer+
auditor native-stage passes, not the original ledger. Producer/auditor cost
qualification uses only the fitted parameters, line-opportunity metadata and
invented strings. It is actual TRAINfitting plus synthetic qualification, NOT
source-free work. Preserve every synthetic record and do not repurpose it as
native observations. Full-size invented density+2000bootstrap timing and two
whole synthetic generation repetitions for GROUP/GLOBAL required perphase.
Admission forecast=1.5*(build+density/bootstrap+sampling_seconds*39/2+30I/O),
<=750s/phase; projected complete outputs<=128MiB. Include all forced-limit
samples in time/storage. Failure=>PARKED_COST, no native query effects/cohorts,
no faster auditor/algorithm, smaller cohort/feature/cap, seed or pilot rescue.
the separately predeclared900s ceiling and preserves any unfinished original.

After two preparation-only blocks make the real decision: execute the full
frozen study if source/math/cost ready, otherwise PARK. Never create more
readiness tasks/source acquisition to avoid this boundary.

## StageII: complete joint predictions and generation

Freeze/commit verified parameters, derived frame identities, complete cost
qualification and exact launch code before native effects. All original groups
and lines, including short lines, remain. Model template supplies only original
line-opportunity counts/group IDs/fold membership; no actual glyph/count/prefix.

For each heldoutfold score the complete cohort under all four proper laws.
GROUP sum is per-leaf integrated density, LINE per-line, COHORT once across
all heldoutgroups, GLOBAL fixed rows. Primary pooled GROUPgain over EACH of
GLOBAL/LINE/COHORT must be>=.01bits/originalnongapglyph with2.5%fixed-fit group-
resampling lower>0, BOTHviews. Six criteria. SPACE/EOS costs remain in the
numerator; denominator is all original nonspace glyphs.2000group resamples
WITHIN original heldoutfolds, original group sample sizes, NumPyPCG64seeds
11740000/11740001, same donorindices across contrasts. Recompute complete joint
densities/denominator for each draw, including duplicate group instances; no
pergroup allocation of a fixed cohort penalty masquerading as a resample law.
Fits never update. Ranges are adaptive fixed-fit summaries, not population CIs.

Generate39fresh whole cohorts/view, all original line-opportunity counts, for
GROUP and GLOBAL. PythonRandom seeds1174000+view*1000000+fold*1000+rep GLOBAL;
1274000+view*1000000+fold*1000+rep GROUP. Separate seeds/laws, no claim of paired
counterfactual trajectories. GROUPurn state initialized once per group, GLOBAL
none; raw contexts reset perline, initial glyph drawn/charged eachline. No native
LINE/COHORTcohorts needed; their proper joint predictive controls remain required.
Save every string, source-opportunity pointer, glyph/word counts, forcedcap flag,
seed and final RNGstate; independent full replay. Generated draws are never
selected/replaced for feature values or length.

Frozen joint features, computed on the NEWall-nonempty population:
B=P(nextword startsq|preceding ends y)−P(q|other ending), pooled all withinline
boundaries; C=equalmean cross-line exact SINGLEword collision over groups with
K>=3, average within group then equally over groups with>=1such line; meanK=
pooled all-line word count. One-word/short lines and null group measures remain
explicit in all ledgers, no forced D or omitted opportunity. NewK>=3source
identity control implies old observed D remains the same measurement; original
old-model outcomes are not regraded. Old strict-only C/meanK are not numerical
comparators for this enlarged population.

Coverage BEFORE feature comparisons: observed and EVERYgeneratedcohort must
have>=20Cgroups,>=20Dgroups,>=100boundaries in EACH Bconditioning class, BOTHviews.
Failure=>UNASSESSABLE_JOINT_COVERAGE/all original draws kept/no replacement.
For each model/feature use39cohort median and linear2.5/97.5percentile envelope.
Flag if observed is outside envelope AND absolute observed−median exceeds
B1/20,C1/1000,D1/10,meanK1/2 respectively. GROUPmust have NOflag in ANY of all
eight view/feature cells, plus generated GROUPforcedcap fraction<=1/1000 perview
over ALL39cohorts. GLOBALresults/forcehits diagnostic, cannot rescue GROUP.
These are finite practical adequacy checks, not equivalence, pvalues or meaning.

COMPLETE_RANDOM_ROW_CRITERION_MET only if all six predictive criteria, joint
coverage, all eight GROUPfeatures and both tail-rate checks pass; otherwise
CRITERION_NOT_MET (or exact source/cost/coverage failure as appropriate).
Retain positive subresults/negativegroups but no favorable view/feature/role/
length/mean/state/prior/smoothing/endpoint/cohort/threshold rescue. A better
joint density is not an established historical mechanism or breakthrough.

## Correctness, resources and continuity

Necessary checks before data: metadata-first protected-body traps, sole min3
exemption/unchangedtokenization/exactoldsubset/fold/duplicate/empty/cap barriers;
positive normalized raw row hierarchy; exhaustive finite-line mass through tiny
caps, no empty/trailingSPACE/forcedEOS update; exact Dirichlet moment versus
prequential score and ticket-urn law; LINE/GROUP/COHORTone-line and GROUP/COHORT
entire-leaf marginal identities; causal update/group reset/common calibration;
independent density/count/bootstrap duplicate-instance arithmetic; all feature,
coverage, tail/conjunction gates and new original/derived pass limits. Reuse
qualified integer CDF/source/count/conditional probability instruments. No new
normalizer, generic runtime or reader infrastructure. Freeze every change before
its relevant new data use, preserving original qualification failures honestly.

Native hard900s/128MiB/phase, glyphcap4096 intrinsic to this model, source decode
caps as above. Checkpoint each fold/cohort, notify expectedCPU/storage before
machine-bound runs, official quota after blocks/before expensive work. At the
pause original Goal, never mark deciphermentcomplete for quota. All artifacts/
TEMP/cache local, no GPU/cloud/install/push/publication/contact/reset/purchase/
scheduledresume. Each phase gets a plain-language report, exact exposure closure,
state/session/registry update and useful local commit. Review at cycle18block6,
then continue justified research while allowance remains. No stop merely at
source/fitting/report/commit/review. Exact source/population/rowprior/lifetimes/
cap/feature/budget/grid closes on outcome; no retuning under a new name.
