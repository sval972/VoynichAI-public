_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E389 — Ambiguous splits move real ink, and higher scores can prefer wrong boundaries

This outcome-informed diagnosis preserves E387's strict reader failure. D1/D2/D3 PASS; **D4 FAIL**: no primary incorrect partition ties the known correct partition's maximum mean score. However, in diagnostic brightness transfer, a uniquely highest mean score can belong to an incorrect pixel partition. [Protocol](../experiments/E389_PRINTED_PARTITION_AMBIGUITY_PROTOCOL.md); [frozen registration](../data/metadata/E389_preregistration.json).

## Complete route and pixel findings

All207known constructed cases, all380complete graph routes and386selective source pattern records were independently replayed. The exact target counter agrees with direct ordered-label equality. Every source foreground pixel belongs to one ordinal unit per route; repeated identical letters retain separate ordinal ownership. Every route has a distinct ownership vector, so the ambiguities are not duplicate blank-padding routes.

| Cutoff | Cases | Routes / matching-known-spelling routes | Cases with supported true spelling | Ambiguous cases with real ink reassignment | Nontruth routes |
|---|---:|---:|---:|---:|---:|
|100diagnostic|69|110/110|61|30|49|
|130primary|69|133/133|69|35|64|
|160diagnostic|69|137/137|69|34|68|

The eight darker no-path cases remain in the69-case denominator. At primary130, all35ambiguous cases contain an alternative that changes ordinal pixel ownership. The64incorrect alternatives move between2and17foreground pixels each. All69supported primary spellings equal source truth, but the stronger E387 unique-partition gate still fails34/69.

## Exact quality comparison

The predeclared diagnostic computes exact per-unit Jaccard, sum, mean and minimum, and retains all maxima **within the supplied true sequence**. This uses control truth for diagnosis; it is not an unknown-word decoder, confidence estimate or replacement acceptance rule. At reference130, correct units have score1byconstruction. All69correct partitions are uniquely highest by mean. No primary false-ownership maximum tie is observed, so the prospective D4tie prediction FAILS.

Exploratory reporting of the already frozen maximum/ownership records gives:

| Cutoff | Unique mean maximum | Unique maximum has source-correct pixel ownership | Unique maximum has wrong ownership | No path |
|---|---:|---:|---:|---:|
|100|61|60|1|8|
|130|69|69|0|0|
|160|69|56|13|0|

The incorrect maxima still emit the known spelling. For `t100_next_gap0_x`, the source-correct x/y boundary is33; moving it to32 reassignsfivepixels and increases mean score from48101/54008to71091/77401. No boundary is repaired or adopted. Exact raw spans, moved-pixel IDs and every competing score are preserved in records. These are constructed-source conditional observations, not handwriting error rates or a new method's validation.

## Verification, inference and limits


Producer PID3664 exited0 in9.035guarded seconds; auditor PID19592 exited0 in7.044guarded seconds, storage guards clean. No new image/view/download/native/protected text, dictionary, model training, GPU or Azure. [Independent validation](../results/E389/v1/independent_validation.json).

Observation: multiple accepted splits assign real pixels differently while producing the same supplied identities. Inference: local thresholded shape support does not certify a physical partition. Further observation: changing brightness can make a false pixel partition score higher. Therefore score maximization alone is not a certificate of intrinsic glyph boundaries. It does not follow that the spelling is wrong, or that a particular Voynich unit interpretation is right.

Next distinguish a spelling-only reader question from the stronger boundary question. Any new policy must preserve E387FAIL, refuse incomplete/ambiguous spellings, retain physical alternatives and qualify missing/altered-source controls before a separate known-handwriting trial. Do not lower thresholds, force word length or select a target for decoding. No language or decipherment is established.

## Plain-language explanation

**Question.** Are the competing splits genuinely different, and can the highest score tell us which split is right?

**Approach.** Track every ink pixel through every accepted split, then compare the unchanged shape scores with the known construction.

**Findings.** The competing splits really move ink between letters. In the exact reference images, the correct splits score best. In slightly different brightness versions, the highest score sometimes chooses the wrong boundary even though the letters stay the same.

**Limitations.** We built these examples and already know their alphabet and spelling. The result does not read Voynich. Scores are not probabilities, and a good-looking match is not proof of the physical letter boundaries.

**Next step.** Test word-spelling support separately while keeping the boundary uncertainty visible. Preserve the failed stronger test and check negative controls before handwriting.
