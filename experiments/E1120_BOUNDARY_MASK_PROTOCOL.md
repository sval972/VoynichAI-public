# E1120 — Word law versus local graphic gaps on the same boundary masks

27 October 2026. Prospective, before new code/fits/native mask outcomes. TRAIN
only. This is a different observable from E1112/E1118, not a rescue of either
closed word-production version or E1119's sparse physical panel.

## Bounded decision and prior-work constraints

Question: does a proper word law predict the **complete observed placement of
spaces**, beyond a local gap law, when both receive the same unspaced glyph line
and observed word count? Local graphic cutting and lexical token production can
yield similar first/last-symbol frequencies but predict different mask weights.
Neither fitted mathematical law is identified as a historical writing process.

One candidate question in this packet. E003/E008 establish spacing/unit sensitivity,
not this conditional-mask comparison. E009–E011 supply lengths/boundaries while
predicting signs. E128/E713 measure ordered endpoints at supplied cuts. E1112/E1118
predict complete words but still receive boundaries/slots. E700–E704 qualify and
test word division on constructed known-language controls; no native application
is inferred from their success/failure. Their fixed key-search/prior grids remain
closed. No sound mapping, dictionary, language ranking or key search is proposed.
E022/E263/E330 duplicates and E1119 support failure remain parked unchanged.

This test changes an actual manuscript decision: whether a local four-glyph gap
rule suffices relative to this specific normalized word law for observed cuts.
A positive result prioritizes nonlocal token structure for further mechanism
tests, not meaningful words. A negative closes this particular word-mask law;
it does not prove arbitrary spaces, absence of language or all local processes.

## Inputs, supplied information and scope

Unchanged E030 strict native TRAIN ZL and IT EVA, E005 five physical-group folds,
original memberships and split. Entire physical groups fit/evaluate separately.
All original eligible lines remain, no score/length/word-type selection. Verify
every source record is TRAIN and page/group membership agrees before selection.
No full raw corpus parse, protected text, new source/image or prior partial repair.

For each line concatenate its original EVA tokens WITHOUT changing any signs.
The input to both predictors is that unspaced codepoint sequence s of length L
and original token count k. The target is its original k-1 cut positions among
L-1 internal gaps. First/last line boundaries and k are explicitly supplied; word
lengths, internal cuts, first word and meaningful segmentation are not supplied
to prediction. Original arrays/cuts are retained for evaluation, never fitting
on held groups. Strict eligibility and related witnesses limit generalization.

Use only EVA for this question. Concatenating word-canonical STA can reveal or
alter unit boundaries when spaces move; this protocol does not silently equate
that stream with a newly canonicalized unspaced EVA string. This preserves both
original witnesses and all existing STA evidence without using an oracle about
new candidate word units. No claim that EVA codepoints are historical letters.
The alphabet is E1112's unchanged25-codepoint tuple abcdefghijklmnopqrstuvxyz;
unsupported/empty input stops with a preserved support partial, no repair.

## Two complete conditional laws

**GAP4.** For every fitting line, every internal codepoint gap is one Bernoulli
observation, labeled cut/noncut by its original token mask. Context has two
unspaced codepoints on each side, with distinct BOS/EOS padding at line ends.
Fit global cut probability Beta(1/2,1/2); back off exact adjacent (left,right)
pair counts to global with strength20; back off exact four-glyph counts to pair
with strength20. No spaces in the context, cut-history, token role/length, page
metadata or extra context search. Fitting and evaluation context generation is
identical. All g_i are strictly between0and1.

For a mask b with exactly k-1cuts, unnormalized weight is
product_i g_i^b_i (1-g_i)^(1-b_i). Normalize over ALL choose(L-1,k-1) masks.
This is a local graphic-gap law conditioned on total cuts, not independence
after that conditioning. The unconstrained Bernoulli probabilities are not the
conditional cut marginals and must not replace them in calibration scoring.

**WORD_QY.** Reuse the qualified E1112 WordPrior/StoppedUnits recipe: half empirical
whole-word frequency and half proper stopped order2 unit law, alpha1/10 and
strength20 backoff, positive EOS, no target length. Fit all original words from
other-fold lines under one ALL role. No canonicalization/merge or new dictionary.
Let Q(w) denote this proper law and m its first-q mass. From fitting NONINITIAL
words only, count q-start versus not-q by preceding-y flag. Let
p_b=(n_q,b+20m)/(n_b+20). First word uses Q; later words use
B(w|previous_end)=Q(w)*(p_b/m if w startsq else (1-p_b)/(1-m)).
The q/y factor is exactly the qualified compact event reweighting. It keeps the
established local constraint in the word comparator; it is not E1118's weighted
class table or a refitted q-base factorization. EOS and every spelling are charged.

For a candidate k-part segmentation of s, its weight is Q(first segment) times
the k-1 B densities, using the actual immediately preceding codepoint in s at
each proposed cut. Normalize over every nonempty k-segmentation of the SAME s.
This is a conditional boundary-mask law. Neither its normalizer nor a count of
familiar words is a probability that tokens have meanings. k and the entire
future glyph stream are supplied to BOTH laws; this is not causal glyph prediction.

## Exact finite target, numerical execution and retained artifacts

Both laws are positive on the same finite mask space. Represent either by
segment weights W[j,i] for nonempty s[j:i], with GAP4 accounting for every interior
noncut and every segment-ending cut exactly once. A forward sum over segment
count/end position computes the full partition; a separately derived backward
sum yields conditional marginal cut probabilities. Do not approximate by the
best mask, top candidates, greedy segmentation or a maximum word length.

Binary64 log-domain production avoids underflow on long hypothetical segments.
Qualified exact rational LM rows/first normalization/empirical frequencies and
q-event probabilities are converted to logs only after fitting counts are fixed.
Compute substring LM logs incrementally without pruning. Infinite-word properness
comes from the existing EOS instrument; finite mask normalization is exact in
definition and approximated numerically with tested error limits.

Save all fitting word/LM/gap counts, source/fold identities, original cut masks,
all proposed WORD_QY segment log weights, local g_i, log numerators/partitions,
complete-mask log probabilities, conditional cut marginals and their residuals.
Marginals must sum to k-1 within1e-8; any violation stops with original partial.
No rescaling a failed sum or changing tolerance. Preserve all negative groups,
folds, repeated words, unseen words, empty contexts and original source arrays.
Do not infer or output a translated/repaired word division.

## Frozen endpoints and interpretation

Primary equal-physical-group gain WORD_QYoverGAP4: for each group sum complete-mask
bit losses across its lines, divide by sum(L-1) internal gap opportunities. Give
groups equal weight. Require gain>.01bits/gap and lower2.5% whole-group bootstrap>0
in BOTH witnesses. Use2000paired group draws random.Random(1120), reset per view,
no refit. Show pooled, every group/fold loss, all negative contributions and both
resampling limits. No population confidence or fresh-confirmation interpretation.

Joint calibration check: WORD_QY's equal-group mean squared marginal-cut error
(Brier loss per available internal gap) must be strictly lower than GAP4 in both
witnesses. Conditional marginals come from the normalized same-k mask laws. No
MAP tie handling, favorable segmentation selection, literal-word accuracy, new
threshold or extra model is needed. Retain Brier differences if primary fails.

MASK_WORD_LAW_SUPPORTED only if both primary and calibration checks pass both
witnesses; otherwise CRITERION_NOT_MET. A technical/support failure is an original
partial with affected primary unassessed, not a negative or repaired run. The
frozen two-law/alphabet/context/shrink/word-prior grid closes after assessment.
Neither result establishes word identity, allography, language or semantics.

## Qualification, audit and finite work budget

Register source/protocol identities before new code, code/tests before native
fits. Reuse the original qualified WordPrior/EOS and independent E1112 word oracle
and count builder. Source-free small-alphabet exhaustive masks must agree with
forward/backward partitions, full-mask probabilities, cut marginals and Brier;
sum probabilities1and marginals k-1. Test k1/kL, singleton input, impossible k,
strict support refusal, proper q-event normalization, all empty-backoff contexts,
fold/source isolation, gap feature alignment and original-cuts reconstruction.
Known constructed local-gap and word-law controls test both directions on their
finite mask distributions; these qualify the actual comparison, not generic key
recovery or a language benchmark. Test underflow stress and paired aggregation.

Independent native auditor reconstructs source arrays/cuts/folds, all fitting
counts, exact prior rows and q masses. It independently builds every proposed
segment weight and uses separately coded probability sums/marginals/score groups
and all bootstrap draws without production mask/gap/scoring functions. Shared
qualified word instrument is explicitly labeled, not independent historical truth.
All discrete identities/counts exact; segment log weights/line bit scores/group
gains must agree within1e-9 absolute, gap probabilities/marginals within1e-10;
native marginal-count residual<=1e-8. No post-native tolerance change or rescue.

Local CPU/stdlib/available NumPy only, no installation. Expected1–4minutes producer,
2–6minutes audit,900seconds/phase and256MiB outputs hard cap. Checkpoint each
fold/view and preserve incomplete ledgers at a cap. Source-free cost probe uses
fixed synthetic lines before fit, not a native timing peek; if infeasible park
before native rather than extend a generic apparatus series. Notify before long
run. After two prep blocks execute qualified native comparison or park dependency.
Plain-language report, records, local commit and next scientific decision while
actual account allowance remains. No source acquisition, pixels, protected scope,
publication, push, contact, cloud or reset.
