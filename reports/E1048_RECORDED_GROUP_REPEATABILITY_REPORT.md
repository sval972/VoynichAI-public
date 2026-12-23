# E1048 — Recorded group-count repeatability

## Plain-language explanation

**Question.** When a supplied writer label writes the same supplied character
label twice, is the number of serialized groups always the same? Is equal count
more common for matching labels than all different labels from that writer?

**Approach.** Keep every TRAIN record and validate the entire supplied crossed
matrix before comparison. Independently pair both repetitions. One program
enumerates every different-label pairing; another multiplies count-bucket sizes
and subtracts matching labels. The parent verifies full source projections,
every matched pair and complete implicit control membership/count matrices.
No group, writer or label is selected because it produces a favorable outcome.

**Findings.** Exact outcomes follow. Primary True means at least one matching
pair differs; secondary True means matching agreement strictly exceeds the
off-diagonal control by exact integer cross multiplication. A complete negative
is False; a failed source/actor/cap gate is unassessed, never a partial-source
estimate. The full two-repetition and control denominators are preserved.

**Limitations.** Supplied identities are not authenticated physical writers or
glyph truth. Count differences can have several causes; equal counts do not
establish equal segmentation, motion or physical pen-contact boundaries. The
descriptive control reuses records and writer labels, so it is not an independent
sample, significance test or unseen predictive evaluation. Byte-identical source
copies and independent software calculations are not independent empirical
witnesses. Full JSON decoding includes coordinate-bearing original containers;
no coordinates enter the projected metadata or a new feature/geometry. E1045
remains failed/retired, E1046oracle ceilings unchanged, E1047prose unread.
No providerTEST, native manuscript, language/key/meaning/decipherment inference.

**Next step.** Use this bounded evidence to constrain observation-unit assumptions,
preserving mismatches as well as matched agreement. Stronger physical-group or
native claims require independently supported observations and a new frozen
question. Do not refit the retired classifier, select stable cases or open TEST
to force a positive result.

## Complete authored aggregate

Matrices are row-major for repetition1count1..5 by repetition2count1..5.
Signed difference vector runs-4..4. Writer rows are supplied writer number,
matched equal count, matched total, control equal count, control total.

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "P1": "RECORDED_GROUP_COUNT_REPEATABILITY_ONLY",
  "prediction_pass": true,
  "secondary_prediction_pass": true,
  "projection": {
    "records": 7760,
    "recorded_groups": 12382,
    "matched_pairs": 3880,
    "matched_equal": 3726,
    "matched_different": 154,
    "control_pairs": 372480,
    "control_equal": 156682,
    "matched_matrix_rowmajor_1_to_5": [
      1952,
      40,
      4,
      0,
      0,
      55,
      1424,
      18,
      4,
      0,
      0,
      19,
      314,
      5,
      0,
      0,
      2,
      6,
      35,
      1,
      0,
      0,
      0,
      0,
      1
    ],
    "control_matrix_rowmajor_1_to_5": [
      99085,
      73402,
      16868,
      2167,
      94,
      74596,
      54887,
      12891,
      1645,
      77,
      16739,
      12627,
      2682,
      382,
      18,
      2204,
      1607,
      382,
      28,
      3,
      48,
      37,
      9,
      2,
      0
    ],
    "signed_difference_minus4_to4": [
      0,
      0,
      2,
      80,
      3726,
      64,
      8,
      0,
      0
    ],
    "per_writer_equal_total_matched_control": [
      [
        1,
        94,
        97,
        4589,
        9312
      ],
      [
        2,
        94,
        97,
        3867,
        9312
      ],
      [
        3,
        97,
        97,
        3938,
        9312
      ],
      [
        4,
        96,
        97,
        3868,
        9312
      ],
      [
        5,
        94,
        97,
        3906,
        9312
      ],
      [
        6,
        92,
        97,
        4218,
        9312
      ],
      [
        7,
        97,
        97,
        3840,
        9312
      ],
      [
        8,
        97,
        97,
        3944,
        9312
      ],
      [
        9,
        89,
        97,
        4167,
        9312
      ],
      [
        10,
        95,
        97,
        3892,
        9312
      ],
      [
        11,
        96,
        97,
        4418,
        9312
      ],
      [
        17,
        96,
        97,
        3881,
        9312
      ],
      [
        19,
        96,
        97,
        3710,
        9312
      ],
      [
        20,
        94,
        97,
        4353,
        9312
      ],
      [
        22,
        91,
        97,
        3591,
        9312
      ],
      [
        23,
        91,
        97,
        4164,
        9312
      ],
      [
        25,
        94,
        97,
        4124,
        9312
      ],
      [
        26,
        92,
        97,
        3541,
        9312
      ],
      [
        28,
        93,
        97,
        3730,
        9312
      ],
      [
        29,
        93,
        97,
        3960,
        9312
      ],
      [
        31,
        94,
        97,
        3840,
        9312
      ],
      [
        32,
        94,
        97,
        3675,
        9312
      ],
      [
        34,
        92,
        97,
        3807,
        9312
      ],
      [
        35,
        91,
        97,
        3901,
        9312
      ],
      [
        37,
        92,
        97,
        3750,
        9312
      ],
      [
        38,
        95,
        97,
        3913,
        9312
      ],
      [
        40,
        94,
        97,
        3622,
        9312
      ],
      [
        41,
        92,
        97,
        3780,
        9312
      ],
      [
        43,
        93,
        97,
        4019,
        9312
      ],
      [
        44,
        89,
        97,
        4149,
        9312
      ],
      [
        46,
        92,
        97,
        3686,
        9312
      ],
      [
        47,
        87,
        97,
        4295,
        9312
      ],
      [
        49,
        88,
        97,
        3864,
        9312
      ],
      [
        50,
        92,
        97,
        3669,
        9312
      ],
      [
        52,
        93,
        97,
        3741,
        9312
      ],
      [
        53,
        89,
        97,
        3842,
        9312
      ],
      [
        55,
        94,
        97,
        3876,
        9312
      ],
      [
        56,
        94,
        97,
        3615,
        9312
      ],
      [
        58,
        94,
        97,
        3847,
        9312
      ],
      [
        59,
        96,
        97,
        4090,
        9312
      ]
    ],
    "logical_pairs": 376360,
    "primary": true,
    "secondary": true,
    "exact_rate_cross_product_margin": 779934320,
    "provided_identities_only": true,
    "physical_or_native_reference_admission": false
  },
  "complete_ledgers_identical": true,
  "inputs_identity_after": true,
  "physical_or_native_reference_admission": false
}
```

Raw/checksums/uncertainty/separate witnesses/frozen protocols/results/splits/exposures/27originalpartials/LFS/map and closed scopes preserved. All owned children ended/no pending reading; artifacts local. No push/publish/contact/cloud/provision/reset.
