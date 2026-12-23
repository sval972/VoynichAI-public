# E992 — Editorial span endpoints shared by every cheapest alignment

## Plain-language explanation

**Question.** E991found that a cheapest alignment can respect every annotated
abbreviation. How often must EVERY cheapest alignment visit both boundaries
of a complete annotated span?

**Approach.** Preserve the complete original E013cohort and scalar edit costs.
One program uses exact counts of all shortest paths through each vertex; the
other forbids that vertex and checks whether an equally cheap path survives.
The annotations query the graph; they never constrain the original optima.
Both compare complete numeric/hash ledgers without selecting a traceback.

**Findings.** Among 21615 changed-word span events, 21177 have both endpoints forced, 437 have one forced, 1 have neither forced, and 0 are censored. The all-spans-forced criterion is False.

The negative forecast was already a logical consequence of E991's436outside
abstentions. Its confirmation is not independent evidence; the endpoint/span
coverage is the new development measurement. Original cost compatibility,
outside match certificates, source decisions and censors remain separate.

**Limitations.** A mandatory endpoint is an exact scalar-coordinate fact under
this score, not an independently observed physical boundary, glyph or meaning.
Both forced endpoints do not identify the internal edit path or abbreviation
reading. Optional endpoints do not make the annotation wrong. Shared-coordinate
events, repeated words and all source/edition/tool/runtime dependencies remain
explicit. Exact path counts are not probabilities or confidence levels.
Count saturation or resource exhaustion yields None, never a forced boundary.

The selected Old Norse annotated cohort supplies boundaries unavailable for
Voynich and the Casebook pair. The later entity definitions and editorial
selection are not independent image adjudication. No transfer accuracy,
language, key, sound, meaning or decipherment is established. E989'scertificate
remains conditional; E988originalpartial/E990handbook route remain closed.

**Next step.** Close this fixed localization calibration. Do not tune costs,
prefer a traceback, remove difficult spans or launch a generic larger toy.
A substantive next reading claim still needs a distinct physical/historical/
semantic constraint and separately justified source, with uncertainty retained.

## Preservation

All63226source records/59158accepted/4068excluded and21615span events remain in
source order with original byte anchors, event identities, classes and source
checksums. Every separate endpoint event is retained even at shared coordinates.
Private paired text remains ignored/local-only; original public inventory is
unchanged. Ledgers contain numeric/hash facts, never source letters/chunks.
Human sees one bounded aggregate, not coordinates or source words. No XML
reparse, new tokenization, normalization, source/model/corpus/native admission.
47TRAIN28VAL26FINAL/splits/exposures/separate witnesses/frozen negatives/LFS/
commit map and26original partials/absences preserved. Local artifacts/commits;
no push/publication/contact/cloud/provision/reset. GoalACTIVE/about1%remaining,
with completion/checkpoint reserve.

## Verification and exact aggregate result

Original independent final SHA256 5815e0b4f3cc471fca837d1cbd4afdbb91dc085c5aa0dd7f742e5aef05fd316b.
961 owned binary distance pairs; 456 annotation cases including 388 explicit complete-path constrained minima; 47 frame/gzip/class/record cases; complete ledger, six reader faults, three disagreement modes, six fresh outer flows and report/runtime controls PASS before actual source. Both readers/controllers ended0.

```json
{
  "records": 63226,
  "accepted": 59158,
  "excluded": 4068,
  "classes": {
    "unchanged": 37883,
    "marked_changed": 21275,
    "marked_unchanged": 0
  },
  "marked_spans": 21615,
  "changed_cost": {
    "complete": 21275,
    "censored": 0,
    "compatible": 21275,
    "incompatible": 0,
    "global_cost_sum": 41302,
    "span_cost_sum": 41302,
    "gap_sum": 0,
    "max_gap": 0
  },
  "outside_by_class": {
    "unchanged": {
      "records": 37883,
      "outside_total": 156899,
      "agree": 156899,
      "contradict": 0,
      "abstain": 0,
      "outside_unassessed": 0,
      "inside_unscored": 0,
      "universal_pairs": 156899,
      "universal_censored_records": 0,
      "contradicting_records": 0
    },
    "marked_changed": {
      "records": 21275,
      "outside_total": 52578,
      "agree": 52142,
      "contradict": 0,
      "abstain": 436,
      "outside_unassessed": 0,
      "inside_unscored": 10,
      "universal_pairs": 52152,
      "universal_censored_records": 0,
      "contradicting_records": 0
    },
    "marked_unchanged": {
      "records": 0,
      "outside_total": 0,
      "agree": 0,
      "contradict": 0,
      "abstain": 0,
      "outside_unassessed": 0,
      "inside_unscored": 0,
      "universal_pairs": 0,
      "universal_censored_records": 0,
      "contradicting_records": 0
    }
  },
  "boundary_by_class": {
    "unchanged": {
      "records": 37883,
      "span_events": 0,
      "distinct_queried_vertices": 0,
      "start_mandatory": 0,
      "start_optional": 0,
      "start_censored": 0,
      "end_mandatory": 0,
      "end_optional": 0,
      "end_censored": 0,
      "both_forced": 0,
      "one_forced": 0,
      "neither_forced": 0,
      "span_censored": 0,
      "affected_records": 0,
      "fully_forced_records": 0,
      "necessity_censored_records": 0,
      "path_unique_records": 37883,
      "path_tied_records": 0,
      "path_censored_records": 0,
      "max_path_count_bits": 1
    },
    "marked_changed": {
      "records": 21275,
      "span_events": 21615,
      "distinct_queried_vertices": 43229,
      "start_mandatory": 21609,
      "start_optional": 6,
      "start_censored": 0,
      "end_mandatory": 21182,
      "end_optional": 433,
      "end_censored": 0,
      "both_forced": 21177,
      "one_forced": 437,
      "neither_forced": 1,
      "span_censored": 0,
      "affected_records": 435,
      "fully_forced_records": 20840,
      "necessity_censored_records": 0,
      "path_unique_records": 5905,
      "path_tied_records": 15370,
      "path_censored_records": 0,
      "max_path_count_bits": 5
    },
    "marked_unchanged": {
      "records": 0,
      "span_events": 0,
      "distinct_queried_vertices": 0,
      "start_mandatory": 0,
      "start_optional": 0,
      "start_censored": 0,
      "end_mandatory": 0,
      "end_optional": 0,
      "end_censored": 0,
      "both_forced": 0,
      "one_forced": 0,
      "neither_forced": 0,
      "span_censored": 0,
      "affected_records": 0,
      "fully_forced_records": 0,
      "necessity_censored_records": 0,
      "path_unique_records": 0,
      "path_tied_records": 0,
      "path_censored_records": 0,
      "max_path_count_bits": null
    }
  },
  "cost_compatibility_prediction": true,
  "prediction_pass": false,
  "P1": "OPTIONAL_EDITORIAL_SPAN_ENDPOINTS_OBSERVED"
}
```

Full numeric/hash ledgers and complete receipts remain in results/E992/v1/run. Original source text is not copied into these artifacts. A uses streaming gzip/row recurrence/rebuilt anchors; B uses bounded zlib member decoding/anti-diagonal recurrence/segment walking. Both rely on existing rank-cut algorithms; owned full-path oracles independently qualify the mathematical interpretation. Shared JSON/zlib/hash/runtime and mechanical serialization are disclosed.
