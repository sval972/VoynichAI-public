_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1039 — UJI declared TRAIN record grammar

## Plain-language explanation

**Question.** Do the isolated training bytes match the documented record format
and writer-character-repetition matrix, and are repeated coordinate points
present within recorded groups?

**Approach.** Parse only the two previously agreed TRAIN projections. A uses
byte regexes/Python integers; B uses manual byte tokens/digit accumulation. Keep
exact values, signed/zero-padded lexemes, original byte spans/endings, labels,
group boundaries, point order and every duplicate. Separate summary algorithms
and parent source-span/token-coverage checks compare complete compressed record
ledgers, full matrix hashes and exact descriptive totals. No raw values are shown.

**Findings.** Both forecasts were True. Exact outcomes follow. Primary concerns
complete grammar and the declared40-writer-label/97-character/two-repetition
matrix; secondary concerns at least one consecutive equal coordinate pair in
TRAIN. These are serialized training-data properties. Supported matrix or
duplicate nonpass is False; unavailable/unsupported/partial/disagreement is None.
Retained partial record prefixes, if any, are not complete-format agreement or
scientific aggregate evidence. A cap-overflow container is explicitly incomplete
and never decoded for matrix/duplicate conclusions.

**Limitations.** Syntax and internal repetition cannot authenticate labels,
physical writers, split honesty, hardware accuracy, physical units, sampling,
pen contact, processing completeness, rights/ownership or manuscript relevance.
Recorded groups are not verified physical pen-contact events. A duplicate
coordinate pair need not mean a pause or sampling interval; timing is unknown.
Provider tst characters/bodies and the combined original member were not parser
inputs. No geometry/raster/normalization/threshold/model fit, human source view,
native text/holdout or physical-reference admission. Same source/provider/OS/
runtime/observer and shared containers are not independent physical evidence.
All material DEVELOPMENT/quarantined/potentially pretrained; native membership
NOT_VERIFIED. E1034contactFalse/E1032bodyABSENT/E1017None/eightabsences and
E1028negative unchanged. No language/key/meaning/translation/decipherment.

**Next step.** Preserve the exact outcome, original lexemes/groups/duplicates
and every partial/conditional absence. Any recorded-polyline control requires
a separately frozen protocol/role; no automatic corpus/physical/native admission.
No encoding/parser/role/cohort/cap/source/subset rescue or test-body access.

## Complete authored aggregate

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "P1": "EXACT_TRAIN_GRAMMAR_MATRIX_ONLY",
  "prediction_pass": true,
  "secondary_prediction_pass": true,
  "projection": {
    "records": 7760,
    "writers": 40,
    "characters": 97,
    "strokes": 12382,
    "points": 452796,
    "consecutive_duplicate_points": 88198,
    "negative_coordinate_tokens": 18,
    "matrix_rows": 7760,
    "matrix_SHA256": "d69a3c82882a021f8c3b10a83274e0053e45544538edbea1b889b1f9d46de4dc",
    "conditions": {
      "expected_records": true,
      "fixed_TRAIN_writers": true,
      "expected_characters": true,
      "all_writers_same_character_set": true,
      "exact_repetition_matrix": true
    },
    "primary": true,
    "secondary": true
  },
  "complete_ledgers_identical": true,
  "retained_partial_record_ledgers_identical": null,
  "inputs_identity_after": true,
  "only_declared_TRAIN_projection_parsed": true,
  "provider_test_or_raw_combined_parser_inputs": false
}
```

