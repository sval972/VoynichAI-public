_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E894 — Retained validator-refusal diagnosis

20Oct2026 America/Chicago. Closed. PASS_SCOPED_PROVENANCE; RETAINED_VALIDATOR_FAILURE_MARKERS_AGREE.

## Plain-language explanation

**Question.** Why did the independent checker refuse E893's retained control

**Approach.** We reapplied the unchanged frozen pure validator to the same two
retained receipts/artifacts, using two separate exception-tracing implementations
and Python interpreters. We recorded only bounded markers from our own checker:
function, source line, error type and a whitelisted missing-field name. No model
was rerun, image decoded, new control created or score/ranking shown. The frozen
validator's stdlib BPE recheck of the same prompts was permitted; no vocabulary,
token, embedding or tensor values were human-displayed. Exact previous trace
hooks were restored. An operational query had already found a missing BOSkey
before registration; this prior exposure was disclosed, not a blind discovery.

**Finding.** Independent marker agreement:True; exact first-missing-BOS
prediction:True. Derived bounded projection:
```json
{
  "roles": [
    {
      "role": "producer",
      "markers": [
        {
          "line": 34,
          "exception_type": "KeyError",
          "key": "tokenizer_BOS",
          "key_omitted": false
        }
      ],
      "trace_restored": true,
      "prior_trace_present": false,
      "validator_returned_valid": false,
      "state_valid": true,
      "accepted_F64_returned": false
    },
    {
      "role": "reference",
      "markers": [
        {
          "line": 34,
          "exception_type": "KeyError",
          "key": "tokenizer_BOS",
          "key_omitted": false
        }
      ],
      "trace_restored": true,
      "prior_trace_present": false,
      "validator_returned_valid": false,
      "state_valid": true,
      "accepted_F64_returned": false
    }
  ],
  "missing_static_tokenizer_keys": [
    "tokenizer_BOS",
    "tokenizer_EOS"
  ],
  "prediction_missing_BOS_is_first_failure": true,
  "no_recognition_scores_or_decisions": true,
  "original_E893_result_unchanged": true
}
```
The first confirmed blocker is missing tokenizer_BOS configuration in both retained checks. This explains their first refusal, not recognition ability or every possible later blocker.
E893's original NOT_READY result, original final and one summary remain unchanged.
No recognition prediction has been accepted or revealed by this diagnosis.

**Limitations.** Both processors share the frozen validator, CPython tracing,
OS, JSON/hash/BPE primitives and retained evidence; this is not external
scientific replication. A source-line marker can cover several predicates and
does not prove that no later blocker exists. No missing raw message, partial
probe or historical result was reconstructed. A missing configuration field is
not a failed biological-recognition measurement, nor evidence for a manuscript
plant, language/key/cipher family, word meaning or translation. Sourcehistory
lookup UNKNOWN cannot prove first use or pristine evidence.

**Next step.** Separately register a retained-output reevaluation with explicit tokenizer configuration taken only from E893s already frozen protocol and pinned BPE definition. Qualify/freeze that complete schema before any score disclosure. Keep original source outputs, model, prompts, masks/layout/recipes, tolerances and RAW4-AND-MASKED4 criterion fixed; no new model run, threshold adjustment or E893backfill.

## Correctness and preservation

18 fresh current owned-fixture cases/five controller
failure stages, plus2 realistic owned-payload tests
passed. These distinguish missingBOS, missingEOS, populated configuration and
an earlier unrelated refusal; verify nonnull trace-hook restoration, cap-stop
restoration, foreign-function exclusion, unknown-key omission, source/receipt
identity, strict summary cap and no raw values. Each payload test repeated52
reads of one owned602112Bfinite tensor; no actual E893artifact or BPE body was
used in qualification. Initial tracing qualification also passed; prior source
editions/receipts preserved before selective call-entry filtering, which avoids
tracing unrelated helper/generator frames without changing admitted exception
markers. E865/E893 contracts reused unchanged are not new experiments.

Actual BASE3.13/BUNDLED3.12 -I-S-B/freshprefix/projectCACHE-TEMP processors,
zero audit denials/network/unownedprocesses/targetimports/nativeversionqueries.
Exact original configuration/checker/two receipts/82
retained artifacts and BPE identity preserved. No font parser, PNGdecode,
weightbody/model/forward/native/holdout. Freeze3920bindings/
32selected runtime fingerprints; final3942
bindings. Driver79.421882s/guard85.414221s. One2425
ASCII diagnostic summary COMPLETE/exclusiveintent/strictpairedreturn; all owned
children ended.194closed scopes/15originalP0partials.

All raw/checksums/separate witnesses/uncertainty/frozen protocols/results/closed
budgets/missing originals/split-exposure logs/holdouts/E847flags/LFS/Gitmap
preserved. No recognition/native/translation admission, push/publication,
contact/cloud/reset. GoalACTIVEtargetaround1%remaining. Protocolexperiments/E894_RETAINED_VALIDATOR_REFUSAL_PROTOCOL.md;
original final results/E894/v1/independent_audit.json;
exposuredata/metadata/E894_exposure_log.json.
