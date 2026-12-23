_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E959 — Exact terminal-role score ranges over uncertain partitions

21 October 2026. Register before implementation or the finite main run. SOURCE FREE.

## Plain-language question and decision

Can a later boundary-based comparison preserve uncertain boundaries instead of
silently calling an unmarked line nonterminal? E955 establishes current marker-
presence code, not physical truth. E957 supplies no explicit physical paragraph
unit; that candidate branch is closed. E037's strict ZL paragraph-matched support
failed and its conditioning family remains closed. E329/E741 also retain failed
support gates. No new native statistic, conditioning/reference grid, threshold,
tokenization, source page, image, model or holdout is permitted here.

Qualify a conditional uncertainty calculation for an ordered artificial region.
Given externally supplied certain/possible boundaries and segment-size constraints,
calculate the ENTIRE feasible range of a named score. If a future supported
annotation yields an ambiguous range, do not select a favored partition. If some
allowed partition leaves a comparison group empty, preserve that undefined case
and withhold a robust-sign assertion. No probability weights or inferred true
partition. The constraints themselves require independent future evidence.

This is a new line-score terminal-versus-nonterminal calculation, not E002's
token-length contrast, E037's r/m reassignment, word segmentation/information in
E698/E709/E713, E113's editorial screen, or E948's pixel components. It does not
repair or retest those results. Mathematical qualification cannot supply physical
boundaries or a historical writing mechanism. No algorithmic novelty claim.
No retrieval/page reading: source-history lookup inapplicable. Relevant completed
reports and H006 reviewed; bounded filename review is not exhaustive novelty proof.

## Input, exact target and proof obligation

An ordered list of n integer artificial scores x[1..n],1<=n<=6. Boundary masks
L subset U subset positions1..n; n MUST belong to both. K includes all L and
no position outside U. K partitions the list from position0 through successive
ends to n. Every segment length is between positive integers a and b inclusive,
1<=a<=b<=6. Inputs bool-as-int, unknown keys, noninteger scores, wrong masks,
missing final boundary, zero/over-cap dimensions and malformed specs refused.

Let k=|K|, S=sum(x[j] for j in K), T=sum(x). For 0<k<n:

    D(K)=S/k - (T-S)/(n-k) = (n*S-k*T)/(k*(n-k)).

The all-singleton k=n partition has an UNDEFINED contrast (empty nonterminal
group); never assign zero or discard it. No feasible K means INFEASIBLE, distinct
from UNDEFINED_ONLY. Both finite and undefined partitions means PARTIALLY_DEFINED;
all feasible partitions finite means DEFINED. Output total/defined/undefined
partition counts, per-k counts/minimum-maximum S/attaining smallest numeric masks,
and global minimum/maximum reduced rational D with smallest numeric attaining
mask on ties. No floats/rounding/probabilities. A robust sign is allowed only for
DEFINED: POSITIVE if min>0, NEGATIVE if max<0, ZERO if both0, otherwise
SIGN_NOT_IDENTIFIED. For every other status robust_sign=null, even if all defined
values are positive. Empty feasible ranges have null extrema/witnesses.

Producer dynamic program states (prefix end j,number k), storing count and min/
max S plus tie-smallest attaining masks. Edge i→j allowed iff a<=j-i<=b,
j in U, and no required boundary strictly between i and j. Base(0,0) count1,
score0,mask0. Append x[j] and end bit. This path recurrence enumerates each
allowed segmentation exactly once. At fixed k, D increases strictly with S;
per-k sum extrema therefore give exact global ratio extrema after comparison
across ALL k. Do not optimize S across variable denominators without k.

Reference independently enumerates ALL2^(n-1) internal masks plus mandatory n,
checks L/U and successive run lengths directly, computes each D as exact rational
and independently constructs counts/extrema/witnesses. It imports no producer
math helpers. Separate certificate checker validates masks, segment lengths,
role counts and attaining sums/ratios, typed schema/complete per-k coverage;
full DP/reference stream equality establishes finite completeness, not physical truth.

## Frozen main universe and direct predictions

All n1..6; every binary score vector in lexicographic bit order; every ternary
internal-boundary status vector (0forbidden,1optional,2required); final boundary
always required. Four length policies, in order [(1,6),(2,6),(1,2),(2,3)], including
infeasible policies on short regions. No deduplication of coinciding outcomes.
Exactly4*sum(2^n*3^(n-1),n1..6)=74648 input questions. Reference visits ALL
2^(n-1) masks per question before rejection:2171624 visits. Main rows canonical
JSONL/gzip retained separately per actor, exact input/output/logical stream hashes;
no per-case dropping or mismatch rescue. Totals are finite-universe counts, not
prevalence, power, independent samples or an estimate about manuscript writing.

Direct hand predictions on x=[0,4,0,2], finalbit8:
- L=8,U=15,a1,b4:8 feasible;7finite/1undefined; finite range[-10/3,3], masks13/10;
  statusPARTIALLY_DEFINED, robust_signnull. L-only D=2/3 does not identify sign.
- Same masks/scores,a2,b4:2feasible, bothfinite, range[2/3,3], masks8/10,
  statusDEFINED/POSITIVE. This constraint is artificial, not evidence to impose it.
- L=U=8,a1,b4:1feasible/finite,D=2/3,mask8/DEFINED/POSITIVE.
- L=U=15,a1,b4:1feasible/0finite/1undefined,UNDEFINED_ONLY/null extrema/sign.
- L=10,U=15,a3,b4:INFEASIBLE,0counts/null extrema/sign.
- Allzero scores, L8/U15/a1/b4:finite range[0,0] yetPARTIALLY_DEFINED/nullsign.

Primary prediction: exact agreement of all74648 outputs, per-k/global attaining
witnesses, typed certificate checks, counts and2171624 reference visits; direct
hand predictions all hold. Mismatch retained as complete contradiction/nonpass,
not tuned, removed or enlarged. Required actual actor/outer failure/missing/deadline
is original P0partial, no rerun/backfill. P0provenance separate from P1mathematical
qualification; no native hypothesis or physical-control admission follows PASS.

## Qualification, execution and preservation

Before main: all n1..3 grid344questions plus six direct hand cases; negative integer
and offset/sign/scale/reversal controls on owned fixtures, undefined/infeasible
distinction, fixed-k denominator check, typed invalid schemas/masks/scores/size/
budget constraints, corrupted counts/witness/sum/ratio/status/sign certificates,
strictJSON/duplicatefinal. Full fresh positive, deliberately wrong expected-count
negative, refusal and caught-exception final flows; six real failed/missing/
deadline actors in BOTHpositions; standalone success. Exact immutable-config
actual outer qualified on owned pre-existing configs including complete outcomes,
missing config/existing final/failure/missing/deadline; never rewrite frozenconfig.

Freeze typed main spec, code/qualified fixtures/runtime/config/checked OP007 stage
manifest, commit locally, completed freeze and launchpermit before main. Separate
owned controller deadline and duplicate-refusing final write/strict reread. Failed
editions preserved; no main sweep beforefreeze. Selected runtime hashes/shared

CPU only expected under2minutes and32MiB scope incl gzip/report/seal/indexarchives;
plan; do not expand limits after actual failure. All new artifacts/TEMP/cache/
env projectlocal, existing runtime readonly. No install/GPU/Azure/cloud/push/
publish/contact/reset. Preserve raw/checksums/uncertainty/witnesses/frozen results/
splits/exposurelogs/47TRAIN28VAL26FINAL/LFS/commitmap/old missing originals.
Every report plain-language question/approach/findings/limits/nextstep; state/
session/local useful commits at milestones. GoalACTIVEtoabout1%, latest25%remaining.
Structural fit is not translation; no language/key/sound/meaning/decipherment.
