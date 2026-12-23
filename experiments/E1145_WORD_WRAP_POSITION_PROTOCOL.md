# E1145 — Ordinary word wrap versus count-driven cuts

31October2026 cycle10block1 BEFORE fitting widths or new cohorts.
TRAIN682ZL/1575ITlineopportunities,43/45groups,fiveoriginalfolds,39cohorts.
No query words/lengths/counts/widths/initials given to either generator.

## Exact shared word supply and two line-formation processes

Q(word) = unchanged E1124 GLOBAL CONT line probability conditional word count1,
using already qualified ConditionalWordSampler(snapshot).sample(rng,1). Thus
one normalized productive word distribution at EVERYposition, no special first-
word state, dictionary, profile, cache, teacher or new spelling fit. K=1 is the
word proposal's definition, not an original-word-count oracle. Q symbols/word
spelling probabilities retain original source alphabet/smoothing/initial law.

For each view/fold, one nominal W=ceil(mean len(original_line) across ALL OTHER
folds' eligible fitting lines), counting EVA codepoints plus one per literal
space. Require W>=3. Width fit uses no target lengths, D, classes or physical
measurement; sameW for all groups in that evaluation fold. Record integer sum,
denominator/sourceindices/bindings, not a new mean/quantile/width grid.

AMOUNT_CUT: unchanged E1128mu/E1129 shared Gamma word-count law, one fresh
Lambda~Gamma(2,mu/2)pergroup, K=3+Poisson(Lambda)peroriginal line opportunity.
Each K independently sampled IIDQwords in sequence, no CONTcrossword history.
This is a new explicit IIDQ reference, not relabeled E1141/E1143 whole-line law.

WORD_WRAP: group starts empty with no pending word and no burn-in. Draw IIDQ
words from its proposal stream. Place the first word even if its length>W.
Append each next word iff len(currentline)+1+len(nextword)<=W, including exact
fit. Otherwise emit current line, carry the SAME unmodified overflowing word
as the next line's first word. Never trim, resample or rewrite an oversized
word. No geometric/line-end alias/extra-token or first-word rule. Its line
counts and lengths are results of wrapping, not sampled old count budgets.

Observe the first n wrapped lines with >=3words for a group with n original
eligible line opportunities. Original study eligibility requires >=3words;
thus this is a selected-line cohort, not the complete physical layout law.
Preserve EVERYgenerated <=2word line, its proposal indices/spelling/length,
and terminal lookahead/pending word. No hidden discarded cases. At most10*n+10
emitted wrapped lines; exceeding cap causes overallUNASSESSABLE, no skipping
group/redraw/burnin/width/eligibility/cap repair. All retained lines assigned
original source identities in source_index order as opportunities, not claimed
historical chronology. Both rivals start fresh per group; singleton groups kept.

For vi0ZL/1IT,fold0..4,rep0..38 and rank of sorted groups IN THATfold:
baseSeed=114500000+100000000vi+1000000fold+10000rep+10rank.
COUNT NumPyPCG64(baseSeed), Q NumPyPCG64(baseSeed+1). Both rivals restart Q at
the SAMEgroupQseed, sharing the infinite proposal stream/prefix as far as both
consume; separate countRNG. This coupling changes neither marginal. Save seeds,
initial/final RNGstates, groupLambda/Kvectors, ALLwordproposal sample traces,
kept/short line index ranges and terminal pending word. No old generatedbody.

Word proposal cap4096events (originalsampler), AMOUNT sampledK<=256, eachwrapline
<=256words, emittedlinecap10*n+10, hard900s/phase128MiB. Any numerical/source/
event/count/line/output/timefailure =>originalpartial/overallUNASSESSABLE,
no redraw/drop/restart/backfill/model/source/precision/threshold/seed repair.

## Primary positional comparison, no rescue dashboard

Observed D exactly E1141: firstwordlength−meanWITHINLINEinterior excludingLAST,
equal lines within physicalgroup, equalALL43/45groups. Verify pinned original
E1141observed aggregates after recomputing from E1122 derived originals. Both
generate exact original numbers of RETAINEDeligiblelines in each group. Count/
glyph/shortline rates descriptive, not heldsame. Do NOTcalculate C or retest
closed profile cohorts. Both may still fail recurrence and other constraints.

39cohortlinear2.5/97.5envelopes/median, margin.10 D. Flags UNDER if obs>upper
ANDobs−median>.10, OVER symmetric, elseNOT_FLAGGED. Primary
WORD_WRAP_POSITIONAL_CRITERION_MET iff WRAPobservation INSIDEenvelope and
abs(obs−median)<=.10 BOTHviews ANDAMOUNT_CUTUNDERbothviews ANDWRAPmedian exceeds
AMOUNTmedian by>.10 bothviews. Otherwise WORD_WRAP_POSITIONAL_CRITERION_NOT_MET.
Allfourflags/cohort/group records kept. No one-view, endpoint, subgroup, width,
quantile, class, Q, startingstate, burnin, shortline or threshold rescue.

Positive supports this fixed typed-unit line-formation mechanism for D only,
not true ink widths, chronological writing, language, translation or a complete
generator. Negative constrains this finite configuration, not all wrapping.
Adaptive TRAIN/related witnesses/known positional prior art; no certified
breakthrough absent novelty/confirmation/review. Full wrap marginal text density
is NOTcomputed; proposal trace density is not substituted for it.

## Qualification and independent audit

Reuse7word/count/samplerchecks. Necessary newchecks: exact greedy toy streams,
oversized/exactfit/carry preservation and shortline eligibility/caps; finite
two-word-length enumeration showing geometric first-length selection versus
IIDamountcut meanD0; independent RNG seed/prefix lifetimes; fit-width isolation
and closed-source guards; opposed positional criteria/partialfailure fixtures.
Independent audit uses original-row SamplingOracle for EVERYword, separate
explicit greedy wrap/index reconstruction, Gamma/Poisson/RNGreplay, exact
FractionD/group/statistics and independent39quantiles/decision. Tolerance1e-8
natswordtrace/1e-10statistic; Neumann10000steps/1e-14rhs unchanged. Full inventory,
short/oversized/pending counts and prefix identity checks, no native repair.

SourcefreecostreuseoldE1131forecast199.40086233877952 as conservativebase PLUS
1.5*benchmarkseconds*88023/4000 perimplementation. Benchmark2000invented groups
with2keptlines=4000pairedopportunities, mu8,W48, samefixed 25glyph invented word
law from qualification helper; no native models/dimensions/pilot. Includefull
worddraw/cut/retained/short accounting. Require<=750s/phase/outputforecast
88023*1300<=128MiB; failureparks nativev1ABSENT/no alternate implementation,
auditor/pilot/cohort/width/cap rescue. Freeze producer/auditor/helpers/tests
before first native fit-width/cohort; qualify once, retain all logs.

Only unchanged E1122derivedTRAIN originals, E1124GLOBALsnapshots,E1128countmu/
metadata,E1141pinnedobserved aggregatereceipts andoldqualification/code. Original
E1142metadata/teacher/profilefit/protectedVAL/FINAL/providerTEST/STA/raw/private/
processed/images/retrieval/E1135VALfeatures CLOSED/NOTINPUT. Existingclosed
onset/profile/count-family/cache/prefix/ordinal/physicalscope remainclosed.
No new acquisition, package install, GPU/cloud/push/contact/publication/reset/
purchase/wait/schedule. Allartifacts/TEMPinside repo. Notify long phases, check
actualallowance before/afterblock. Afteraudit/report/plainlanguage/seal/records/
state/localcommit, choose next justified action; no stop at study/review/commit.
