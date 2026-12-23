_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1159 — Finite edit production after matching conditional beginnings

31 October 2026, cycle13block3 qualification/block4 execution. New prospective
TRAIN-only study; no native frame read until complete qualification/code/query
freeze and local commit. Source-free mathematical proposals/tests are preparation.

## Plain-language candidate decision

Can a finite page-memory edit mechanism predict complete manuscript words beyond
an already strong local spelling model, while retaining that model's beginning
constraint? Compare EDIT (copy/substitute/insert/delete), COPY (exact memory only),
and FULL (the strongest frozen profile spelling law). Select this question after
E1158 undermined a leaf-specific interpretation of shape persistence. More
profile/unit variants rank lower; another near-word permutation repeats E022/
E023's restricted-support problem. No physical/meaning acquisition prerequisite.

Constraint check: E022/E023 have weak within-line mutable support, so they do not
exclude all production mechanisms. E027/E068's fixed published copy outputs miss
boundary dependence and vocabulary jointly; their branch-tuning scope stays
closed. E340/E346's trained stopped edit transducer/quarter-mixture on1602pairs
fails versus ENDING even after MAP fitting; no old operator/weight/fitter rescue.
E1133's alpha20 wholeword cache on all prior page/group words loses CONT, although
PAGE wins relative to GROUP. E180/E182/E185/E188 supplied-length allocation/cache
results are not complete word-generation laws. E996 is a different within-word
copy-sign/resource necessary condition, unchanged. E1131/E1132 recurrence misses
remain, and no new mechanism is accepted solely for better likelihood.

This proposal has a genuinely different prediction: memory changes the whole
remainder distribution but EXACTLY preserves the frozen conditional first-glyph
law per class/history/remainingK. Its finite one-edit channel sums every duplicate
path and has no trained transducer parameters. COPY control isolates exact
recurrence; a shared integrated rate charges uncertainty instead of selecting
another cache strength. Positive/negative outcomes change this named version's
priority, never establish copying as historical origin or meaningfulness.

## Sources, history, exposure and fresh passes

Known-SHA lookups E1159_ZL_history.json / E1159_IT_history.json ran before
registration; UNKNOWN_INDEX is not first-use evidence. Manual E1134 original
support failure and E1153 completed source scope establish old TRAIN provenance.
Read their completed reports and exact closures. No ordinal effect/gate rescue.

Only two original E1134 derived TRAIN slot frames:

- ZL_EVA results/E1134/v1/ZL_EVA/frame.json.gz SHA
  18de378871ad74f9f274e68d223a9b99cce06d2fe992a2aabb804382dfd8f648
- IT_EVA results/E1134/v1/IT_EVA/frame.json.gz SHA
  d1c9b1837828eb030435210365b3f1c790ab2189ef52db27fa312a7039eabce9

One NEW producer and one auditor compressed read/decompression per file, exclusive
markers BEFORE I/O/hash from same bytes,16MiBcompressed/64MiBdecoded. Derived
packet JSON includes old ordinal pools/expectations/edges decoded but unused;
only original complete TRAIN slots/identities enter word scoring. Reuse separate
E1153 frame constructors, preserving every2257line/88group/19933word identity,
original folds, strict spaces, literal EVA glyph units and source order.
TRAIN split/page/fold checks BEFORE scores, all original groups and>=100lines/view
required. No held-out source, raw E030/corpus, image, STA, old teacher/fit labels,
E1117partial or grammar source. All old source budgets remain zero/CLOSED;
new TRAIN scope is authorized routine research, unrelated to standing VAL grant.

Frozen E1151 parameter-only bundle supplies FULL A/B profiles, prior pi and mu
for the ORIGINAL excluded fold only. Fit-group isolation lists inherited from
E1153 registration and checked per query group. No ensemble of other TRAIN fits,
new fit, target class, supplied word length or given firstword. Every firstword
is predicted/charged. Adaptive TRAIN, related witnesses, no pristine inference.

## Three proper complete models

FULL draws the shared Gamma WORD count vector before spelling, conditioned on
original number of line opportunities. One class A/B with original pi is drawn
once per physical group. Each line resets to ROOT and uses the unchanged proper
FULL(line|K), all original glyphs/SPACES/EOS and P(totalK) charged.

Factor FULL(line|K) into next-complete-word kernels using the qualified E1133
WordKernel. At a word with m remaining words and previous last glyph v,
let p0(u)=p(u)*H_m(state,u)/sum_t p(t)*H_m(state,t), ROOT at line start or
row(v,SPACE) otherwise. It is the EXACT conditional first-glyph law, not raw
initial frequencies, a binary q/y factor or a free observed first glyph.
Let b(word) be the original normalized complete-word kernel.

PAGE memory contains all already-paid words on the same literal page, in original
source-index order. It resets on each page identity, retains separate interleaved
page states, never sees the current word before scoring. This order is source
bookkeeping, not verified writing chronology. No fit/heldout vocabulary is stored.

EDIT proposal Q: choose donor uniformly among past occurrences; choose COPY,
SUBSTITUTE, INSERT, DELETE each with probability1/4. COPY emits donor. SUB chooses
one of L positions and one of G=25 fixed glyphs uniformly, including unchanged
replacement. INS chooses one of L+1 gaps and a glyph uniformly. DEL chooses one
of L positions; deleting a one-unit word yields empty. Every duplicate operation
path contributes probability. Alphabet is fixed from TRAIN parameter profiles.
Define Q_first(u)=sum_nonempty word beginning u Q(word), strictly positive for
all u from substitution/insertion. The normalized edit kernel is
e(word)=p0(first(word))*Q(word)/Q_first(first(word)). Empty outcomes are excluded
by this explicit first-glyph conditioning, not silently counted as words.
Thus EDIT's first-glyph marginal equals p0 exactly; lengths/remainders predicted.

COPY proposal conditional on first u uses occurrence count(word)/count_first(u).
If count_first(u)=0 use the FULL remainder law for that u, so COPY also preserves
p0 and has normalized support. First-ever page word falls back to FULL in both.
No arbitrary smoothing, donor window, learned edit operation or target length.

For each memory model draw w~Beta(1,1) ONCE per physical group, independent of
class; next-word density (1-w)b+w e. Integrate w exactly after all complete words.
For a fixed class this equals FULL density times integral product_i[(1-w)+w*r_i]
dw, r=e/b. Stable normalized Bernstein coefficient recursion; auditor uses
unnormalized elementary coefficients plus factorial beta weights. Zero edit
support is r=0, never dropped; empty-memory factors are exactly1. Both class
likelihoods integrate their rate then original pi is integrated once per group.
Count density is identical/charged in all three models, not free count slots.

The first-glyph equality is CONDITIONAL on class/history/K. Integrating class
with differing data posteriors can change unconditional boundary statistics;
this is not a guarantee of matching observed edge MI or complete free-generation
adequacy. The likelihood test only evaluates the stated production component.

## Frozen predictions and outcomes

Primary conjunction: equal ALL physical-group means of EDIT minus FULL
uses original literal glyphs excluding spaces as denominator; SPACE/EOS events
remain charged in every probability. The EDIT minus FULL gain must be
range>0 for both contrasts in BOTH views => FINITE_EDIT_PREDICTIVE_ADVANTAGE.
If this fails but COPY minus FULL>.01/lower>0 BOTH => EXACT_MEMORY_ADVANTAGE_ONLY.
Otherwise EDIT_CRITERION_NOT_MET. All points/ranges/groups/pooled values reported,
including negatives and mixed witnesses. No new margin/unit/rate/op/donor grid.

2000paired physical-group score resamples/view, seeds1159000/1, linear2.5/97.5
percentiles; same group indices for all three contrasts, no fit or source reopen.
Secondary descriptive diagnostics: how many current targets have exact past-copy
support, edit-only support, zero edit support, empty-page fallback; retain every
word with both class base/first/edit/copy densities and pre-observe memory size.
These are finite support/accounting, not inferred copied fractions or meanings.

## Qualification, resources and closure

Source-free scientific checks: exact finite path mass including empty deletion;
inverse target scoring versus rational forward path sums with repeats/duplicates;
full conditional first-marginal identity and analytic GEN tail; current-before-
observe/fallback; exact-copy first support; Beta integral versus all latent
assignments including zeros; no-support/equal-law identities; normalized first
and wholeword telescoping; source/fold/protected barriers and fixed decision.
Retain prefreeze 1-ulp test-equality failure/correction (no algorithm changed).

Reuse E1153qualified20array/allK harmonics cost61.387producer/41.728auditor seconds,
E1133 WordKernel/WordOracle normalization and density checks. New source-free
25glyph/1000donor/25000word scoring timing and5000factor rate timing must forecast
each phase<750s. No native cost pilot. Hard900s/phase/128MiBoutputs/250million
coefficient updates, rate degree5000/group, memory100000words/10000types/page,
audit2milliondistinct edit forms/page, original word/line support cap4096.
No native widening or faster-auditor rescue after failure. Local CPU only.

Checkpoint each group/word ledger. Independent audit gets one new TRAIN pass,
alternate frame/word density/harmonics, rational forward edit paths, separate
copy occurrence counting/Beta coefficient normalization/count/class/summary math.
Common parameter/source/runtime definitions disclosed, not external confirmation.
Any failure preserves original partial, retires all unused new passes, closes
the exact channel/control/rate/memory/margin/source/cost grid without retuning.
Complete/audit/report/plain-language interpretation/exposure/state/session/seal/
localcommit then select the next justified action. No cloud/push/contact/publication.
