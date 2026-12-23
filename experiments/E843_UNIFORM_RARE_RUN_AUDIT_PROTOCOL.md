_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E843 — Conditional audit of the known uniform rare-initial-run calculation

Register before implementation or actual-grid computation,19October2026.
Inputs are the already viewed E841section9 and E842additive encoding editions.
No new source PDF/page/text/image/code, network, native/protected corpus, fitting,
language model, glyph reading or decoding. Original E841P1partial remains unchanged.

## Plain-language question

The known paper uses a simplified independent-letter model and explicitly
approximates independence between overlapping eight-word windows. How accurate
is that approximation under its own uniform assumptions, and do its rounded
numeric examples follow its expression? Its assumption statement says47letters,
while its next formula uses26; quantify both specifications without guessing
which is intended or accepting either as a manuscript alphabet.

This is a check of a named calculation, not another generic cipher/toy success.
Even correct arithmetic would not make iid word initials a realistic language
model, identify native words/sentences/letters, explain source preprocessing,
establish a pastiche, or translate anything. The nonuniform French vector was
not located in the read window; do not invent one or label that model replicated.

## Frozen model, grid and source interpretation

Let m be the supplied uniform alphabet size, n the length of one continuous
opaque-symbol stream, and r the minimum identical-symbol run length. Event:
at least one contiguous run of length>=r, allowing any repeated symbol. Longer
runs qualify and produce overlapping windows. No sentence-boundary resets or
claim that manuscript spaces preserve words. This is distinct from the source's
general specified-letter problem; keep single-window fixed-letter probability
m^(-r) separate from any-letter probability p=m^(1-r).

Actual grid: m in[26,47], r=8, n in[8,20,100,1000,10000,40000,50000],14cells.
W=max(n-r+1,0). Expected matching-window count E=W*p. Paper approximation
A=1-(1-p)^W; optional Poisson comparator1-exp(-E), never recast as exact. No actual
native statistic is computed.40,000is a supplied scenario length, not an accepted
corpus count. Explicitly translate the paper's later word-count variable k to n;
do not conflate it with the earlier run-length k.

Primary independently implemented calculations:

- Producer: safe current-run-length state probabilities, absorbing first-hit
  mass, Decimal precision100. Changing symbol contributes (m-1)/m to state1;
  equal next symbol contributes1/m to next run length or the hit state.
- Reference: first-hit renewal recurrence with directed-rounded Decimal90bounds.
  H_n=0 for n<r, H_r=m^(1-r), and for n>r,
  H_n=H_(n-1)+(m-1)/m^r*(1-H_(n-r)). A first new completed run has a different
  preceding symbol and a run-free prefix; this supplies a distinct decomposition.
  Outward interval arithmetic/clipping to[0,1] preserves enclosures. Shared
  Decimal/runtime limits disclosed; no independent external mathematical review.
- Reference approximation check: exact rational binomial alternating-series
  enclosures, even16/odd17partial sums when W*p<=1/2; finite exact polynomial
  when W<=17. Convert outward at90digits. Do not apply an unqualified series
  bound outside that domain. Producer evaluates A directly at100digits.

Qualification before actual14cells: direct opaque-word enumeration for
m2/n0–12,m3/n0–9,m4/n0–7 and r2–8,217questions. Compute event truth from direct
run grouping and count all matching windows, not the producer state algorithm.
Both exact-integer state and first-hit recurrences must equal rational truth.
Check interval containment against exact Fractions and producer precision.
Synthetic rare/adjacent-window inclusion-exclusion fixtures use other parameters,
including m101/r7/n7–8 and m5/r8/n200; no actual26/47grid is run in qualification.
Check invalid types/domains, no-window cases, bounds, rounding and deadline paths.

## Preregistered predictions and reporting gates

P1 QUALIFIED_UNIFORM_RUN_MODEL_ONLY requires every actual point inside independent
event/approximation enclosures of absolute width<=1e-70, appropriate invariant
checks, complete14cells and qualified source-free controls. A comparison failure
is not a model result; preserve partial/failed cells and stop without tuning.

Prediction1: A/exactH is>=1 within verified precision; structural equality at n=r.
Prediction2: approximation relative error is<=10% on every cell. This is a
project tolerance stronger than the paper's order-of-magnitude claim, not a
promise made by the author. Also report factor10compatibility separately; do
not call a failure of the stricter tolerance a refutation of the broader claim.
Prediction3: exactH26/exactH47>10 for every matched n. These are prior expectations
from the declared model/overlap structure, not pilot results. No rescue grid.

SourceTable13published A(n),m26/r8 only:
8→1.245e-10;20→1.62e-9;100→1.16e-8;1000→1.24e-7;
10000→1.24e-6;50000→6.2e-6. Prediction4: all are compatible with the computed
paper expression under declared decimal nearest-rounding intervals of half one
unit in the last printed digit, closed endpoints. Source rounding policy is not
established; this is an explicit checking interpretation, not a demand that an
approximate statement be exact. PASS if the verified result interval is contained,
FAIL if disjoint, UNKNOWN if boundary overlap remains. No source-table fitting.

P2 APPROXIMATION_WITHIN_PREREGISTERED_TOLERANCE_ONLY if the10%prediction passes;
FAIL_OR_UNKNOWN otherwise, preserving independent model qualification separately.
P3 NO_NATIVE_LANGUAGE_OR_MECHANISM_INFERENCE always. Nonuniform exact overlap/
French replication NOT_READY_WITHIN_READ_SCOPE for missing full vector, no claim
of whole-paper omission. Separate event scope, specification effect, rounding
compatibility, numerical error and scientific model adequacy in the report.

## Execution, provenance and completion

Freeze exact source-edition/audit/code hashes, parameters, predictions and actual
clean registration/qualification scripts/guards/logs/chronology; commit before
remainingbudget/checker<=60s; end/wait children and retain partial outputs on
timeout. Disk154/NTFS140stop/no nextstage; no hardOS/service guarantee. Expected
CPU<2min/elapsed<5min/newstorage<10MiB, local CPU/noGPU/environment/cloud.
All caches/TEMP/artifacts project-local. Record precisions, runtime fingerprints,
code/inputs, complete tables and failed versions. Actual staged fixtures must
exercise positive/disagreement/missing/failed/deadline final paths; real owned-
process success/failure/timeout controls end. Failed required checker remains
original P0PARTIAL/no backfill or original-final rerun.

Independent final before interpretation, plain-language report/state/scopedseal/
localcommit. No source or native/protected exposure, source-retrieval rescue,
pristine/independence/translation claim, publication/push/contact/provisioning/reset.
Research ACTIVE target29%remaining; latest71%remaining/29%used.
