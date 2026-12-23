# E385 — Retaining detached ink in a supplied printed alphabet

## Question and frozen scope

Does keeping every pixel in every component assigned to a printed-letter cell improve threshold transfer, with E374's reference, normalization, scorer, score/margin gates and coverage requirement unchanged? This new mask policy was motivated by E375's observed fragment loss. E374's failed single-major-component policy remains unchanged. These are supplied identities in a historical printed key, not recovered letters or handwriting generalization.

The [protocol](../experiments/E385_ALL_OWNED_INK_TEMPLATE_PROTOCOL.md) and [registration](../data/metadata/E385_preregistration.json) were locally frozen before scoring. Protocol P1–P6 correspond to implementation G1–G6 in order; the label convention does not change predictions. All same-owner components, including small noise, are retained. Unknown ownership remains unassigned. No post-outcome filtering or threshold tuning occurred.

## Observations

All six predictions PASS. Primary grid 32, reference cutoff 130:

| Query cutoff | Correct accepted / 23 | Wrong accepted | Refused | Unique forced top correct / 23 |
|---|---:|---:|---:|---:|
| 100 | 21 | 0 | 2 | 23 |
| 160 | 23 | 0 | 0 | 23 |

The predeclared engineering requirement was at least 21 correct and zero wrong at **both** primary cutoffs. Sensitivity grid 16 accepts all 23 correctly at both cutoffs; it is not substituted for the primary result. Related thresholds of one printed source are not independent samples or handwriting trials.

At primary cutoff 100, `a` and `c` remain refused: their correct top Jaccard scores are exactly 31/39 and 149/190, below 4/5. Their former forced wrong tops (`i` and `a`) are now correct. `d` and `x` change from refused to correctly accepted. E374 primary accepted counts were 19 and 23; E385 counts are 21 and 23. This comparison identifies the effect of the declared whole-owned-mask change within this fixed pipeline, not which added pixel alone caused the improvement.

All 23 reference masks are distinct. All 92 registered replication/translation invariances hold. All 46 alias and two blank controls refuse. All 92 cyclic wrong-key controls recover zero original identities: supplied identity labels remain essential and cannot be inferred from shape matching alone.

## Scientific verification and retention

Twenty fixtures pass (12 preserved E374 plus eight source-union/rejection fixtures). The independent auditor imports no production normalizer, scorer or source adapter. It replays all 69 cell/threshold pixel-membership checks, proves old major pixels are subsets of the new same-owner unions, and exactly reproduces 138 normalized shapes, 232 score records / 5,382 rational score entries and 92 invariances. Full component provenance, unknown pixels, scores, alternatives, refusals and controls are retained in [results](../results/E385/v1/independent_validation.json).

Producer PID 15392 exited 0 in 2.969 guarded seconds; auditor PID 5536 exited 0 in 8.942 guarded seconds. Both storage guards were clean. No download, new source image view, native corpus, protected folio, GPU or Azure resource was used.

## Inference, limits and next decision

Observation: the declared small-fragment retention policy passes the fixed printed threshold-transfer gate. Inference: discarded components can contain useful letter information even when a single major connected component remains. This does not establish an intrinsic character partition, a historical word reader, a Voynich key or language. Same-source reference matching and a supplied alphabet are limited controls.

Next qualify a sequence decoder which exposes all accepted character partitions and refuses ambiguity or incomplete searches. Test its exact arithmetic on exhaustive small graphs, then on constructed multi-letter controls before any independently registered handwritten-word trial. Do not choose boundaries or word length from the expected reading.

## Plain-language explanation

**Question.** Were we losing important parts of letters by keeping only their biggest connected ink patch?

**Approach.** We kept every ink piece already assigned to each letter and left the recognition rules unchanged. A separate implementation checked the pixels and every score.

**Findings.** The reader now safely accepts 21 of 23 letters in the darker image, up from 19; it accepts all 23 in the lighter image. It still refuses two difficult letters instead of guessing. Keeping small fragments helped this particular printed alphabet.

**Limitations.** We already know the identities in this printed key. The result does not tell us what Voynich letters mean, and handwriting may behave differently. Recognizing isolated letters also does not tell us where letters start and end in a word.

**Next step.** Build and test a method that keeps all plausible ways of splitting a word into letters. It must report ambiguity and failed searches before we try reading a historical handwritten word.
