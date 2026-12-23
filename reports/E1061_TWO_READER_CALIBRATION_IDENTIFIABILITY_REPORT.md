# E1061 — Agreement does not identify physical accuracy

## Plain-language explanation

**Question.** Could a future study infer how often two readers are right simply
from how often their answers agree? The local OP013 packet has no real responses;
we need to distinguish repeatability from accuracy before collecting any.

**Approach.** Construct three exact hypothetical models. Each assumes readers
are better than chance and independent conditional on the hidden reference answer.
Calculate their visible answer-pair tables in two separate programs, then check
all19,800registered rational candidate settings and analytic boundary witnesses.
The second program solves a linear system and enumerates all eight possible
hidden-answer/reader-answer combinations. No image or actual response enters.

**Findings.** Both programs agree on every retained candidate and all witnesses.
All three primary models yield68%agreement and kappa0.36. Yet the first assigns
both readers80%accuracy; the second assigns90%and72.5%; the third assigns both
78.8%with36%underlying positive prevalence instead of50%. All these primary
models have nonzero conditional errors in both directions and preserve informative
label direction. They are not obtained merely by swapping positive/negative names.
Exact hidden-reference bounds in this model permit prevalence9/34..25/34 and an
individual reader's accuracy17/25..1, with explicit boundary constructions.

**Limitations.** These are constructed feasible sets, not estimates, confidence
intervals, six-form outcomes or claims about actual readers. Actual conditional
independence, common tasks, skill and reference truth are not established. The
packet's multiple and uncertain response categories were not recoded as binary.
Finite grid coverage does not prove continuous bounds; the separate algebraic
necessity/sufficiency argument supplies those. Two programs share the rational
library/runtime/premises, not independent human or documentary testimony.

**Next step.** In any separately frozen annotation study, report agreement and
alternatives as repeatability. Do not label it physical accuracy without additional
justified reference/calibration assumptions. Imperfect readings can still be
useful with uncertainty; perfect segmentation is not required. No reviewer is
confirmed or contacted, no collection/scoring protocol is opened, and the packet
and original E813failure remain unchanged. The independent physical/meaning
evidence priority remains; this is a design safeguard, not a manuscript reading.

## Exact result and algebra

The explicit proof is [retained separately](../experiments/E1061_ANALYTIC_CALIBRATION_PROOF.md).
All valid and invalid grid decisions are retained in two complete ledgers.

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "P1": "EXACT_SOURCE_FREE_CALIBRATION_MODELS_AGREED",
  "prediction_pass": true,
  "complete_ledgers_identical": true,
  "projection": {
    "witnesses": [
      {
        "name": "BALANCED",
        "parameters": {
          "p": "1/2",
          "a1": "4/5",
          "f1": "1/5",
          "a2": "4/5",
          "f2": "1/5"
        },
        "pair_table": [
          "17/50",
          "4/25",
          "4/25",
          "17/50"
        ],
        "accuracy": [
          "4/5",
          "4/5"
        ],
        "truth_positive_posterior": [
          "1/17",
          "1/2",
          "1/2",
          "16/17"
        ]
      },
      {
        "name": "ASYMMETRIC",
        "parameters": {
          "p": "1/2",
          "a1": "9/10",
          "f1": "1/10",
          "a2": "29/40",
          "f2": "11/40"
        },
        "pair_table": [
          "17/50",
          "4/25",
          "4/25",
          "17/50"
        ],
        "accuracy": [
          "9/10",
          "29/40"
        ],
        "truth_positive_posterior": [
          "11/272",
          "29/128",
          "99/128",
          "261/272"
        ]
      },
      {
        "name": "SKEWED",
        "parameters": {
          "p": "9/25",
          "a1": "9/10",
          "f1": "11/40",
          "a2": "9/10",
          "f2": "11/40"
        },
        "pair_table": [
          "17/50",
          "4/25",
          "4/25",
          "17/50"
        ],
        "accuracy": [
          "197/250",
          "197/250"
        ],
        "truth_positive_posterior": [
          "9/850",
          "81/400",
          "81/400",
          "729/850"
        ]
      }
    ],
    "prevalence_interval": [
      "9/34",
      "25/34"
    ],
    "individual_accuracy_interval": [
      "17/25",
      "1"
    ],
    "observed_agreement": "17/25",
    "observed_kappa": "9/25",
    "primary": true,
    "candidate_count": 19800,
    "counts": {
      "VALID": 3139,
      "R1_RANGE": 6084,
      "R2_RANGE": 10577
    },
    "finite_grid_prevalence_range": [
      "27/100",
      "73/100"
    ],
    "finite_grid_individual_accuracy_range": [
      "17/25",
      "1"
    ]
  },
  "actual_reviewer_data_used": false,
  "actual_reviewer_count": 0
}
```

No source request/image decode/view/native or protected text/feature/model/role
change, actual annotation, contact, publication, push, cloud, provision or reset.
All owned children ended/no pending reading. Preserve raw/checksums/uncertainty/
separate witnesses/frozen protocols/results/split-exposure logs/28originalpartials/
LFS/map/unread/refused/unsupported/closed scopes. Structural fit is not translation;
no language, key, sound, meaning, translation or decipherment established.
