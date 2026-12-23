_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1176 v2 — Prospective addition of the frozen FULL spelling control

1 November2026, BEFORE any native input hash/read/fit/score. Original unused
protocol/registration/owned qualification and exact code remain preserved.
Reason: E1118 already demonstrates that empirical word emissions can lose to
an unmodified spelling baseline. Beating frequency and initial-matched models
alone must not accept a model inferior to the existing FULL word law.

Add FULL as an unchanged third primary comparator: original two A/BWordKernel
components and frozen prior_A, normal causal class filtering by p_c(w), all K
supplied/all complete words scored. No table, model, source, concentration,
projection, weight, seed, old threshold or old comparison changes. FIRST_MATCHED
continues to use LEXICAL's posterior, not FULL's or FREQUENCY's.
LEXICAL must ALSO beat FULL by>.01bits/word withlower>0 BOTHviews; six primary
criteria total. Preserve all prior outputs; require retained old-contrast/word/
filter/vector outputs to match the original owned run after removing only the
new FULLfields and expanded outcome. This is a predata stronger-control amendment,
not a failed-native rescue. V1six proposed input passes UNUSED/retired0; only
v2sixpass source scope may activate. No original source was read for the amendment.

New registration:E1176_v2_preregistration.json; results/E1176_v2; qualification
results/E1176_v2_preparation. Cost/math checks must pass again with the entire
expanded procedure before local commit/native. Source or qualification failure
parks at the two-preparation-block boundary. No native pilot or further menu.

The unchanged original scientific specification follows; FULL addition above
is authoritative where its original four-criterion statements are superseded.

---

# E1176 — Static complete-word successor association with exact initial control

1 November2026, cycle19blocks3–4. Prospective before new code, source payload
hash/read, fitting counts, baseline probabilities or target effects.

## Scientific question and unchanged baseline

Do predecessor-specific successor counts learned on other leaves improve
complete spelling forecasts beyond global word frequencies and exactly matched
initial-character probabilities? This is not language identification or a test
of translated words. Written types are literal EVAstrings with uncertain units.

Reuse frozen E1151TRAINparameter bundle: five otherfold models/view, two A/B
profiles and fixed prior_A. WordKernel/WordOracle give normalized complete
next-word probabilities p_c(w|m,z), where m is remaining words including current,
z is preceding word's last glyph or START. Its first-glyph masses a_c(j|m,z)
are the existing harmonic-weighted initial row. All25initial probabilities
positive/sum1. No target length or future spelling is supplied. K and original
line/group membership ARE supplied. This is conditional complete-word prediction,
not a law for K/layout or a passed free-generation manuscript model.

No new A/B fitting/label interpretation/transition/EM. Priors/profiles are frozen
calibration components, not writers/topics. No E1118state change, E1107first-
glyph rescoring, E1133cache/edit/part-grid rescue, E1173phrase score, E1175motif
variant or E1174population/models/native pilot. All older outcomes remain.

## Static otherfold counts and three proper laws

Fit on ALLavailable frame rows whose original group is in that fold's declared
otherfold fit_groups. Require every otherfold frame group eligible/no querygroup
in fit; retain exact memberships. Never join words across lines. For each
noninitial target pair(u,w), role r=LAST if final word else BODY. Count global
U_r(w), U_r total, U_r(j) initial totals; and successor C_(r,u)(w), N_(r,u),
C_(r,u)(j). No pruning/wordlist/classes/suffixes. Initial words have no count row.
All counts stay fixed through evaluation. Strength20 at BOTH levels, no menu.

For component c, noninitial word:

 d_c(w)=[U_r(w)+20 p_c(w)]/[U_r+20],
 l_c(w)=[C_(r,u)(w)+20 d_c(w)]/[N_(r,u)+20].

Use corresponding exact aggregate first-mass formulas, replacing word counts
by initial counts and p_c(w) by a_c(j). For firstwords set d_c=l_c=p_c and
their first masses=a_c; all firstwords are still predicted/scored.

FREQUENCY and LEXICAL each start their two-class filter at frozen prior_A at
the start of each original physical group. Context resets at every line, class
filter persists over the group's lines in source_index order. Score BEFORE
observing current word, then update FREQUENCY by d_c(w), LEXICAL by l_c(w).
Only these causal latent filters update; no empirical table/query-mean refit.
Source bookkeeping order is not a claim of historical writing time.

Let pi_L be LEXICAL's preword posterior, Dbar(w)=sum pi_L(c)d_c(w), and
Dbar_j the same mixture of d_c initial masses. Let L(w)=sum pi_L(c)l_c(w),
L_j its entire25initial mass vector. The dependent FIRST_MATCHED control is

 FIRST_MATCHED(w|history)=L_(first(w))*Dbar(w)/Dbar_(first(w)).

It uses the SAME LEXICALposterior, not FREQUENCY's posterior. Its virtual
LEXICALfilter updates from its own observed/generated history by the stated
LEXICALrule. Therefore it is a proper normalized history-based law, with initial
distribution EXACTLY L_j pointwise after class mixing. It is not claimed to be
an independent latent-mixture mechanism. This removes initial-calibration AND
class-posterior advantages from the primary LEXICALoverFIRST_MATCHEDcontrast.
For firstwords and unseen predecessor rows, LEXICAL=FIRST_MATCHED exactly.

Global word-frequency cells must remain as a strong benchmark: LEXICAL must
also beat FREQUENCY, not merely an untrained spelling law. First-mass matching
only within each latent component would be insufficient; do not substitute it.
Normalization follows by positive count mixtures and summing each first class.
Store all preword component logs, filter weights, counts, Dbar/Linitial vectors,
three complete word log probabilities and score-before-update lineage.

## Sources, passes and pre-effect support

Exactly three new named TRAIN-derived source passes/phase:

* results/E1151_preparation/TRAIN_models.json.gz,
  SHA8d82bb2b8d3bdf33e0ea0e392ccfb08d52699215535b4caad85548cdd2aa0fcf;
* results/E1165/v1/ZL_EVA/frame.json.gz,
  SHA5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c;
* results/E1165/v1/IT_EVA/frame.json.gz,
  SHA420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b.

Known-SHA histories before registration/activation plus manual E1151/E1153/
E1159/E1165/E1173/1174/1175closures. UNKNOWN not first use/pristine/independence.
Whole-phase exclusive marker reserves3passes; samebyte read/hash/decompress/
JSONdecode once each,16MiBcompressed/64MiBdecoded perfile,256MiBdecoded total.
NEWone producer+auditor each=6passes; failure retires unread slots/no rerun.
No source bodies in code verifier; no old model_freeze binding map followed.

Metadata TRAIN/page ownership and group/fold identity BEFORE spelling access.
All682ZL/1575ITlines,43/45groups,5682/14251words, original K3..64 and word
length1..64 within original kernel domain, basic25EVAalphabet unchanged. No
drop/repair/merge/resplit. Old uncertainty dispositions/partials remain intact.
No original E007metadata/teacher/E030, raw transcription, protected ledger,
STA/providerTEST/image/public-example adoption, new external data or code.

Before any target likelihood, fit/record all ten exact tables and require each
fold>=1000fitting pairs and>=100distinct predecessor-role rows. BOTHviews need
row (depends on predecessor+role only, not target gain). Report all such counts,
negative/zero/fallback cases; all original words/groups remain in scores.
Failure=>UNASSESSABLE_LEXICAL_SUCCESSOR_SUPPORT/no scores, no relaxed gate.

## Frozen primary, accounting and independent audit

Sum complete-word log gains in each physical group, divide by ALLoriginal words
including firstwords, then equally average ALLgroups. Primary LEXICALover
FREQUENCY>.01bits/word AND LEXICALoverFIRST_MATCHED>.005bits/word, each with
2.5%fixed-fit group-resampling lower>0, BOTHviews. Four criteria.2000paired
physical-group resamples/view, NumPyPCG64seeds1176000/1176001, same indices for
both contrasts, linear2.5/97.5quantiles. Also report pooled and all negative
groups; none can replace primary. Ranges omit refitting/adaptive/source uncertainty.

LEXICAL_SUCCESSOR_CRITERION_MET iff all four; elseCRITERION_NOT_MET. No selection
of known/novel words, role, predecessor, lengths, fitting iteration, view, priors,
weights, smoothing, first class, coefficient or threshold after outcomes.
No free-generation adequacy/language/meaning/intermediate-breakthrough claim
from this score alone. Positive evidence needs appropriate prospective/prior-
art/representation assessment before any stronger claim or heldout spending.

Check complete word normalization and class filtering/telescoping; same L_j
matching beyond q/nonq; current-word body-gain cancellation; exact zero for
first/unseen contexts; no table updates; no future word/length access; all original
identities/role counts/fit memberships. Independent auditor rebuilds pair counts
by distinct traversal, uses WordOracle/harmonic first masses and scalar mixture
sums, checks every word/filter/vector/three densities/group/bootstrap/decision.
Float tolerances1e-9nats/word,1e-8nats/group,1e-10bits/word gains; initial masses
sum/match within1e-11; same scientific decisions. Never clip negative gains.

## Qualification, resources and continuity

Reuse existing complete-word/harmonic fixtures. New necessary tests use exact
finite-word Fractions to verify full normalization, post-mixture initial matching,
divergent class filters, pure initial-only negative control, within-initial lexical
positive control, all/unseen/first fallbacks, group reset, training exclusion and
immutability, source/metadata-first/pass barriers and primary bootstrap boundary.
Full-size invented2257lines/19933words/88groups with fixed group folds, all25
letters, word lengths<=64, two profile components/20kernels and complete new
table/score/bootstrap procedure required before native. Save owned inputs,
snapshots/results/checks/timings; no actual parameter or target file read/hash.
Existing qualified kernel array timings can be retained as conservative context;
admission must use the actual complete new owned run, not guessed native cost.

Forecast1.5*(complete owned phase time+30sourceI/O), <=750s each. Hard900s/phase,
128MiBoutput (including prior producer files during audit), localCPU/RAMtarget
<=1GiB by releasing each fold's kernels. Cost failure parks exact version/no
faster auditor, smaller controls, native pilot or timing retry. Commit protocol/
scientific checks/code/input/pass freeze before native source hash/read. Notify
expected duration/storage/caps, checkpoint each fit/fold/group; preserve active
group partial on failure/no rerun or backfill. Report plainlanguage/audit/exposure/
state/session/registries/localcommit then select next action. At most2prep-only
blocks execute/park; review cycle19atblock6 and continue while allowance remains.
Check official usage after blocks/before expensive work; stop near10%REMAINING
with checkpoint/docs/commit reserve and pause originalGoal, nevercompleteforquota.
No cloud/push/publication/contact/subagents/reset/purchase/scheduledresume.
