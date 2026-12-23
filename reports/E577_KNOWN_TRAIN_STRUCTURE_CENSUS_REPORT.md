# E577 — Three-unit words connect the fixed seed without a fallback

The prospectively registered census finds a READY candidate at maximum length three. The two-unit result reproduces E576: 27 eligible types, with only the seed in its component. Allowing up to three units gives 101 eligible types and connects the seed to 96 of them. The fixed earliest-overlap rule selects four types at indices 30, 217, 17 and 1, using exactly eight literal units. No solver or language score influenced this selection.

| Maximum units per eligible word | Eligible types | Seed component types | Exact four-word selection |
|---|---:|---:|---|
| 2 | 27 | 1 | Refused: too few connected types |
| 3 | 101 | 96 | Ready: eight active units |
| 4 | 170 | 169 | Ready: eight active units |
| 6 | 341 | 340 | Refused: sixteen active units |
| 8 | 424 | 423 | Refused: nineteen active units |

The candidate is the first READY limit in the frozen ordered list, not the smallest key count or a favorable decoding outcome. At larger limits the earliest greedy choices differ; their inventory failures are preserved rather than replaced by smaller alternatives. Eligibility and full seed components are nested across limits even though greedy four-word samples need not be nested.

All 718 original known training rows are reconstructed literally in the independent audit. Ten scientific fixtures pass. Production union-find components agree with an independently built word graph and breadth-first search, including every earliest-overlap choice and the candidate rule. Unicode 15.1.0, BASE_MARK, combining marks and original spelling remain fixed. Both storage guards close cleanly in about three seconds each. No new source, protected data, code inference, manuscript reading, GPU, Azure, publication or reset.

This is a structural design result on a known source, not evidence of Sanskrit in Voynich. Connectedness does not promise a unique rule or reading. A separate registered inference test must retain all ambiguity and use the existing conservative domain and limits.

## Plain-language explanation

**Question.** Can we find a small sample whose words share characters, while keeping the original seed and a fixed selection rule?

**Approach.** We gradually allowed longer words and measured their shared-character links before running any decoding.

**Findings.** Allowing three-character groups is enough. The fixed rule supplies a four-word sample with eight units, suitable for the planned control.

**Limitations.** This only chooses a known-text test. It says nothing about Voynich's language or whether the next test has a unique answer.

**Next step.** Register inference on exactly this frozen candidate, keeping the earlier rule domain and search limits, then measure any remaining alternatives independently.
