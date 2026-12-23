_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1118 — Word-class succession versus a direct boundary rule

Prospective26October2026, before new fitting/code/outcomes. TRAINonly. No E1117
repair, protected data, new alphabet or source access. Its originalpartial stays
primaryNone and closed. The present design derives from E1109/E1112TRAINpremises
and E224's constructed state example, not E1117VALwords/group scores/unitN1.

## Bounded selection and scientific question

Does an explicit two-state word-class writing law predict complete words beyond
the compact local boundary rule, and beyond the same classes drawn independently?
Direct endpoint conditioning and latent class succession can both produce q/y
association; succession additionally predicts whole-word choices from earlier
word evidence. The comparator isolates that extra sequential prediction.
Class states have no supplied sounds, meanings, writer or language labels.

At most three candidates reviewed: (1) this complete conditional sequence law,
selected for a new observable prediction and feasible permitted TRAINevidence;
(2) calendar month crib, duplicating LR035/E543's ordinary-script/native-role
obstacle and parked without reopening images; (3) another q/line-memory variant,
rejected absent a new premise after E1107–E1117. No dictionary/lag/threshold rescue.

Authored reports/protocols searched HMM/hidden-Markov/Baum-Welch/latent-class/
hidden-state/word-Markov. E224 supplies a constructed two-state topic, not native
fitting. E177/E183 are pixel readers, not word-sequence laws; E179 is an exchangeable
cache. E1107adds an observed remote ending, E1110a line-q allocation reference,
E1115a whole-line inventory law. E340/E346 edit a previous word. None implements
this fixed two-state autoregressive complete-word comparison. No claim of global
algorithm/publication novelty. Basic forward/backward is established mathematics;
use available NumPy plus qualified word/EOS code, no new installation/tool stack.

## Inputs and exact supplied information

Unchanged E030strict nativeTRAINZL/IT in EVA/STA, original E005five physical-group
folds and E712declared TRAINalphabets. Same E1112noninitial targets/roles and
line templates, no target length/base supplied. First actual word is supplied;
its ending sets first boundary context. Word-slot count, word/line boundaries,
SECOND/INTERIOR/LAST roles and within-line order are supplied, not deciphered.
No cross-line state carry, missing-line bridge or page/writer metadata feature.
Fitting and evaluation groups disjoint. No VAL/FINAL/providerTEST, unit addition,
corpus correction, changed tokenization or witness merge.

BASE is E1112's frozen RAW_QY: proper half-empirical/half-stopped-order2word prior,
alpha1/10/strength20/EOS, exact normalized first-q event adjustment strength20
by c=(role,previous-y). Reuse its fold snapshots and fitting target identities;
any re-instantiated baseline must match original counts and full target densities.
All declared TRAINtargets must have positive BASEdensity, otherwise stop with
support partial, no observed-word removal or alphabet repair. New work is not a
claim that this alphabet covers future protected material.

## Three explicit normalized writing laws

BASE as above. IID2 and CHAIN2 each have two hidden classes and the same smoothed
word emission recipe. Given class s, context c and complete word w:

P_s(w|c) = [C_s,c(w)+20 B_c(w)] / [N_s,c+20].

C is a nonnegative finite table of weighted fitting-word counts; N=sum_w C.
B is proper BASE. Thus emission is a mixture of a finite empirical word law
and B; sum over all nonempty declared-unit words is1without enumerating them.
Empty state/context table uses Bexactly. No target length or future-unit oracle.
This also defines generation: choose empirical branch with probabilityN/(N+20),
sample a word by its Cweight, otherwise sample Bwith the qualified RAW_QYsampler.

CHAIN2: initial class pi_start, then fixed2x2transition Awithin the line. IID2:
same initial-class freedom pi_start, then redraw class independently with pi_body
at every later target (Arows identical). Cdepends on observed preceding-y and
supplied role in both models, so both contain the compact boundary structure.
The context is a function of generated history during generation; marginalizing
classes gives a proper causal word-sequence law. Complete-word density is scored
by prefix filtering, never conditioned on a future word or posterior decoded
state. Both reset at each supplied line. One extra transition degree of freedom
distinguishes CHAIN2fromIID2; show all actual count/vocabulary/parameter dimensions.

## Fixed fitting procedure, no model search

For each other-fold fitting population, initialize hard class1iff target begins
q (EVAq/STAD1), class0otherwise. This known TRAINdiagnostic anchors labels and
avoids arbitrary selected seeds; it is not a recovered grammatical class.
Cinitial has these hard counts by context. pi_start counts first targets +.5per
class. pi_body counts all later targets +.5. CHAIN2Acounts hard adjacent target
classes, with .5per destination; IID2Arows=pi_body. No first-word emission is fitted.

Run exactly20smoothed posterior-count re-estimation steps in binary64. Scaled
forward/backward computes gamma and xi under current complete-word densities.
Update Cby gamma, Nby sumC; pi_start=(first-target gamma counts+.5)/(lines+1).
IID2pi_body=(later-target gamma counts+.5)/(later-target count+1); CHAIN2Arows=
(xi counts+.5)/(row count+1). Fixed shrink20toBASE for every emission/context.
This is a declared smoothed re-estimation algorithm, not a claim of exact Bayesian
posterior or globally optimal likelihood. Log every training likelihood/change,
including increases in loss; do not choose a favorable step/initialization.
Both models receive20steps and the same data/emission freedom. No extra state,
iteration, smoothing, random restart, vocabulary pruning or best-checkpoint rescue.

Preserve initialization and every20parameter/count checkpoint, all line/source/
fold identities, expected-count residuals and exact baseline densities. Save
predicted class priors/posteriors and all three word probabilities for every
evaluation target. Class labels may swap conceptually but no posthoc alignment
to meanings or source groups. Fixed update computations are the fitted mechanism.

## Frozen main and joint endpoints

Primary: CHAIN2overIID2 AND CHAIN2overBASE equal-physical-group mean gain each
2000resamples random.Random(1118), reset perview, same group draw for both
contrasts. No refit, no fresh-confirmation interpretation. Show pooled gains,
all group/fold losses/negative contributions, and IID2overBASE descriptively.

Generate2fixed repetitions perheld fold/new model on identical E1112line templates,
supplying only first word/word-slot counts/roles. Class state and future word
endings generated sequentially. Seeds1118000+1000000*view_index+100000*model_index+
100*fold+rep; vieworderZL_EVA,ZL_STA,IT_EVA,IT_STA; modelindex0IID2/1CHAIN2.
State draw consumes rng.random once, thresholdfirst component. At each emission,
ifN>0consume rng.random for empirical/prior branch; N=0usesBwithout this draw.
Empirical word draw uses another random*Nsummed cumulative counts in sorted word
order, final cumulative forced toNfor floating-roundoff only. Bsampling unchanged
exact-integer RAW_QYsampler. Draw next class only if another target remains.
All seeds/branch rules frozen; no favorable trajectory selection.

Cap256units/word as E1112; preserve exact GenerationCensor prefix/next/full word/
stage and remaining trajectory, no truncation masquerading as generation. Any
censor => GENERATION_UNASSESSABLE, preserve predictive outcome separately.
Joint checks: CHAIN2generated q-rate afteryminusafternoty positive in both
repetitions/allviews. Mean absolute physical-group recurrence error, averaged
over2reps, <=existing frozen E1112RAW_QYerror+.02 in everyview. Reuse those
baseline generation summaries by hash; do not regenerate or tune their seeds.
Show IID2same metrics too, not a substitute endpoint. These are coarse diagnostics,
not proof of complete manuscript imitation or historical mechanism acceptance.

WORD_CLASS_SEQUENCE_SUPPORTED only if both predictive contrasts and both joint
checks pass allviews. Otherwise CRITERION_NOT_MET (or generation unassessable).
Positive result prioritizes this fixed conditional law for a distinct further
prediction; does not establish grammar/topic/language. Negative closes this
fixed two-state/budget/version, not every stateful writing law. No held-out access
or stronger semantic claim is authorized by a positive TRAINresult.

## Qualification, independent audit and finite execution

Source-free exact small-state path enumeration versus scaled forward/backward,
gamma/xi and one update; IIDreduction with identical transition rows; zero/one
target and state/context-empty cases; proper mixture/BASEsupport and explicit
unknown-unit refusal; supplied-history versus prefix filtering; snapshot isolation
and deterministic sampling/censor; group/bootstrap; controlled state-persistent
teacher advantage and state-independent identity control. Reuse E224state math
and E1112EOS/probability/generation qualification, no generic cipher challenge.

Register input/protocol hashes before implementation, code/tests before native
fit. Independent scalar audit reconstructs memberships/contexts/baseline counts,
all20updates/checkpoints, target filtering densities/group/bootstrap and full
seeded generation/diagnostics without production state-model functions. Qualified
word oracle may be shared only as explicitly labeled prior instrument. Floating
checks: stochastic/expected-count sum residual<=1e-10, parameter/density mixed
absolute-relative difference<=1e-9, score/group difference<=1e-9bits. Exact source,
unit, identity, count support and baseline fractions must match exactly. Never
raise tolerance or change implementation after native outcomes without preserving
original failure and a distinct prospective justification.

Available NumPyCPU, no hmmlearn/scipy/install. Expected1–4minutes production and
3–8minutes independent audit; hard900s/phase,256MiB compressed outputs, checkpoint
each fold/view and every fit step. Notify before long run with cap/checkpoint/
storage plan; no restart merely on observation timeout. All artifacts/TEMP local.
After two preparation blocks continue only if qualified/feasible, otherwise park
with concrete dependency; no indefinite apparatus building. No network/GPU/cloud/
contact/publication/reset. Plain-language report, local commit, next action while
actual allowance remains; six-block boundary is review, not an automatic stop.
