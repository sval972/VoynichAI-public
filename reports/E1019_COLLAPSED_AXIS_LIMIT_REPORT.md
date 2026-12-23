_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1019 — Continuity does not uniquely complete per-axis normalization

## Plain-language explanation

**Question.** Can the missing zero-range convention in a mathematical formula
be determined just by making a very narrow shape narrower and narrower?

**Approach.** Two exact calculations checked all32 predetermined synthetic
records, using different arithmetic. Both families shrink toward the SAME
three-point input. We separately derive the identities for every positive width;
the finite examples corroborate the proof, rather than proving an infinite limit.
No real source data, image, score or manuscript was used.

**Findings.** The unique-limit proposition and distinct-limit prediction have
the exact outcomes below. Different nearly constant columns can have the same
constant limiting input but different normalized middle positions. Therefore
continuity alone cannot provide a unique value at that singular input.

**Limitations.** This is a theorem about a specified authored per-axis formula.
It does not reject every alternative model or identify physical coordinates,
pen width, sample meaning, letters, writers, historical or native units. It
does not specify a replacement convention or supply evidence for one. Shared
OS/runtime/observer and synthetic inputs are not independent physical evidence.
No language, cipher family, key, meaning, translation or decipherment established.

**Next step.** Seek an independent measurement or observational constraint.
Keep E1017 forecasts None and its eight original score/group paths absent. Do
not score the eligible51subset, choose a limit path, add an epsilon or create a
zero-range fallback as a repair. The fixed continuity diagnostic is closed.

## Analytic certificate (independent of finite sample size)

For ANY epsilon>0 and q in {0,1}, define the source points
P(q,epsilon)=((0,0),(q*epsilon,1),(epsilon,2)). Each first-column range is epsilon,
and each second-column range is2. Every coordinate differs from the common
limit L=((0,0),(0,1),(0,2)) by at most epsilon, so both families converge to L.

For every positive epsilon, the frozen orientation4 normalization gives
N(P(q,epsilon))=((0,1),(q,1/2),(1,0)), since (q*epsilon)/epsilon=q and the second
coordinate is1-y/2. The normalized middle first coordinate is identically0 for
q=0 and identically1 for q=1. The normalized sequences therefore converge to
different limits. A continuous extension at L would require both to equal its
single value N(L), a contradiction. Thus no continuous extension of this full
normalized-point map exists at L. This statement assumes the usual coordinate
topology and exactly the specified formula, not a physical measurement model.

## Full finite corroboration

Both q at every n=1..16 with epsilon=1/n, complete source and normalized rows,
exact spans/distances, common collapsed input and analytic identities agree.
The first outcome tests the unique-limit proposition; False is the registered
forecast, not a process failure. The second tests the distinct-limit construction.

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "P1": "SOURCE_FREE_CONTINUITY_EXTENSION_NOT_UNIQUE",
  "prediction_pass": false,
  "secondary_prediction_pass": true,
  "projection": {
    "primary": false,
    "secondary": true,
    "cases": 32,
    "families": 2,
    "common_collapsed_input": true,
    "distinct_normalized_middle_positions": 2,
    "all_exact_analytic_identities": true,
    "source_reads": 0,
    "model_scores_computed": 0
  },
  "complete_ledgers_identical": true
}
```

## Preservation

