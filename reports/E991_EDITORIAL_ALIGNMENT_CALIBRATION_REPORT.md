# E991 — Literal edit certainty tested against editorial boundaries

## Plain-language explanation

**Question.** Can the cheapest character-edit alignment follow every explicitly
paired abbreviation boundary? Can a match shared by every optimum conflict with
an unchanged character correspondence supplied by the edition?

**Approach.** Keep all original E013decisions and readings. Reconstruct identical
outside chunks and individually paired marker spans. Compare unrestricted edit
cost with the minimum cost respecting the complete annotation frame. Two separate
programs also compare universal matches with outside-character anchors, leaving
inside-span characters unscored. Complete numeric/hash ledgers agree bytewise.

**Findings.** Changed-word annotation compatibility criterion True. Complete changed costs 21275, censored 0, incompatible 0.

**Limitations.** A boundary-incompatible optimum is not an editorial error or an
identified abbreviation/copying mistake. Full span-boundary constraints are
stronger than preserving only outside letters, particularly with adjacent empty
chunks. Missing universal matches are abstentions; inside-span matches have no
per-character truth label. Cost/universal censors remain separate. Any compatible
annotation frame must have zero contradictory universal outside matches; this is
checked as an internal theorem, not an empirical assumption.

This selected Old Norse edition supplies conditional editorial anchors, not
independent physical-glyph or word truth. Repeated occurrences/pages are not
independent manuscripts. Source definitions postdate the edition; all uncertainty
remains. Source/cache/JSON/gzip/zlib/hash/runtime and mechanical ledger writing are
shared; separate code is not independent historical corroboration. E989's literal
certificate remains true under its own costs, regardless of this calibration.
No alternative costs, preferred path, native feature, decoder or language claim.

**Next step.** Preserve disagreements/censors and calibrate interpretation of
edit certainty accordingly. Do not tune costs, discard records or infer physical
abbreviations/meaning. Real physical/editorial evidence remains a separate gate.

## Preservation

All63226old records/decisions and raw source checksums remain; no E013re-extraction,
word-inverse/entropy/context rerun, normalization or source replacement. Private
paired text stays ignored/local-only; public inventory stays its original bytes.
New ledgers contain only numeric/hash facts, never source words/chunks/markers.
Human sees one bounded aggregate view, not coordinates or text. E990handbook
route, E988originalpartial and all26original absences remain closed. No native/
holdout/model/corpus/anchor admission, translation/key/meaning or decipherment.
47TRAIN28VAL26FINAL/splits/exposures/uncertainty/separate witnesses/frozen results/
LFS/map unchanged. All artifacts local; no push/publication/contact/cloud/
provision/reset. Goal ACTIVE/about1%remaining with finish/checkpoint reserve.

## Verification and exact aggregate result

Original independent final SHA256 1e448baa21144a0077d71dcfbba51847d86976b8dbd166320003aaa45f2f3141.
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
  "prediction_pass": true,
  "P1": "ALL_CHANGED_ANNOTATION_FRAMES_COMPATIBLE_ONLY"
}
```

Full numeric/hash ledgers and complete receipts remain in results/E991/v1/run. Original source text is not copied into these artifacts. A uses streaming gzip/row recurrence/rebuilt anchors; B uses bounded zlib member decoding/anti-diagonal recurrence/segment walking. Both rely on existing rank-cut algorithms; owned full-path oracles independently qualify the mathematical interpretation. Shared JSON/zlib/hash/runtime and mechanical serialization are disclosed.
