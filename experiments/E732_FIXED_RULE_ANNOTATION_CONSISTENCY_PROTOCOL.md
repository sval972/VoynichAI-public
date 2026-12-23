# E732 — Fixed-rule consistency with supplied external TRAIN annotations

16 October 2026, after LR104/E731, BEFORE new consistency outcomes. This is
NOT validation against historical ground truth and NOT reopening E731. Its
complete/unflagged changed-block gate failed and remains CLOSED/NOT_READY.

New question: does the independently fixed E730 rule inventory admit the
written FORM stream from the provider's supplied U words, including uncertain
flagged annotations, and is that relation more selective than one fixed wrong
surface perturbation? Answers concern consistency of annotation representations,
not natural-language accuracy, true pronunciation, unknown keys or Voynich.

INPUTS: all2743 retained E723 PRIOR_TRAIN records/all534 accepted blocks;
frozen E73050sound+2marker lexer/1468triple inventory; E731 readiness records.
No new source/global lookup/dictionary/native/protected body, fit/rank, install,
GPU/Azure/reset. Source boundaries and U words supplied oracles; source QA
metadata partlywritten-derived. Exact reconstruction-key contract UNKNOWN.

Retain every block and all source coordinates. Primary strata fixed separately:
ALL_COMPLETE_UNFLAGGED; COMPLETE_FLAG_PRESENT; INCOMPLETE. Also record exact
source-layer agreement versus mismatch (do not repair/comment-replace FORM).
Incomplete -> NOT_RUN_INCOMPLETE. Complete -> nonempty input/parent validation,
then same literal E730 component/parent conversion as E731, input beforetarget.
Any failure -> NOT_RUN with all diagnostic spans; NO normalization/alias/flag/
partialblock/spacing rescue. Successful target is concatenated per-parent unit
streams; inputs remain separate per-child word streams. Preserve raw sources.

RELATION: fixed supplied word sequence, optional identity at each junction,
plus all1468SOURCE_ASCII_SPACELESS triples (raw literal retained/linked).
For word z_j, prior consumed prefix p and selected(u,v,w), require
z_j = p + s + u with disjoint prefix/suffix consumption; emit s+w. New p=v.
First p empty; final v must be empty. Permit source's nonterminal empty-v
rule; this is an explicit NEW fixed-sequence relation, not a silent E727
grammar edit. All nonoptional u,w nonempty. No fullsplitter pronoun/final-r
hack, dictionary, morphology, ranker or inferred rules. Distinct row IDs count
distinct derivations; do not deduplicate/choose a preferred rewrite.

Exact dynamic programming over word index, anticipated prefix and target
position counts all matching derivations. A separate source-only count sums
all allowed rule derivations without target filtering, NOT distinct outputs
or probabilities. Return one complete rule-ID/emission witness if count>0;
never imply that one returned witness means a unique reading. All paths advance
word index, including possible optional zero-output steps; no cascade/overlap.
Caps10000states/100000edges per query; CENSORED/countnull if exceeded, neverzero.
Keep source-only, actual-target and negative-target censored statuses separate.

NEGATIVE: for EVERY convertible target containing a basic SOUND unit, replace
its FIRST such unit by the NEXT unit in fixed E730sound-key order, wrapping.
Markers stay unchanged; same unit length. If no sound, NOT_DEFINED. One fixed
perturbation, no search/alternative choice. It is artificial selectivity
control, not a natural false-positive rate or a wrong-key decoding benchmark.

Report every block/stratum/identity/changed/conversion/censor disposition.
Counts: identity baseline, targetcompatibility, nonidentitycompatible targets,
negativecompatible targets in the SAME READY_CHANGED/no-censor paired subset,
allsource derivation counts, actual/negative matchingcounts and witnesses.
Raw totals and group/case strata, no pooled language probabilities/p-values.
E731 readyidentity blocks must retain identical conversions and olddispositions.

P1 scientific fixed-sequence fixtures and independent all-record audit pass.
P2 at leastone convertible changed supplied-annotation block is admitted by
the fixed rule relation. P3 actualcompatible changed blocks outnumber their
paired negativecompatible blocks. These are scoped consistency/selectivity
predictions, not fullgrammar adequacy. Failures/censors retained; do not change
rules, conversion, source layers, thresholds or population after outcomes.

Qualify algorithm with sound scientific fixtures: identity/ambiguity, source
empty-right at internal/final positions, prefix consumption, disjointness,
zero-emission optional, terminal prefix restrictions, witnesses, caps, and a
small direct finite product comparison. This does not reopen E727toygrid.
Freeze code before tests/results; outputs before independent audit. Verifier
independently regroups/lexes fullpopulation and uses backward memoisation or
literal product enumeration (producer forward frontier), no producer relation
helper import; verify every exact count/witness/negative and source-only bound.

CPU expected<2minutes;600s/64MiB phase cap, guard/checkpoint. If no convertible
changed blocks, record NOT_EVALUABLE rather than widening. Plain-language
report, keep allprior sources/failures, local seal/commit, scopeCLOSED afterrun.
