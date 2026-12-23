# E1528 — The directed spelling profile predicts better when shared across a page

5 November2026, cycle92block4. **PAGE_SHARED_DIRECTED_PROFILE_PREFERRED, AUDIT_PASS**.

## Plain-language account

We asked whether a successful within-line spelling-and-boundary profile should reset at every line or persist across a page. All models used the same two previously fitted profiles and the same local ending-to-beginning rule. They gave exactly the same probabilities to a line considered on its own. Only the sharing of the hidden profile between lines changed.

Keeping a profile for the page improved prediction by about .060 bits per word in ZL and .071 in IT. Both uncertainty ranges were above zero and both means exceeded the frozen .01-bit margin. This distinguishes the fixed page-sharing mechanism from independent line resets on these training records. It also qualifies the interpretation of E1480/E1491: successful coherence within a line need not be a specifically line-local phenomenon.

The models still omit properties of the manuscript and retain earlier generation failures. This test does not establish a writer, topic, language, word meaning, reading direction or manuscript cause. It uses related transcriptions and adaptively reused TRAIN material. The mathematical idea and page-style precedent are already known. No result meets the intermediate-breakthrough standard.

Next freeze the same comparison for the seventeen reused validation groups under the existing standing authorization, using the previously qualified full-TRAIN parameters. Preserve training and prior negative results whatever transport shows; never call reused groups pristine confirmation.

## Frozen evidence

Equal-physical-group bits per original tail word; 2,000 paired fixed-fit group resamples, descriptive95% intervals.

| Contrast | ZL | IT |
| --- | --- | --- |
| PAGE minus LINE (primary) | +0.059837 [0.018965, 0.091975] | +0.070684 [0.047881, 0.092465] |
| GROUP minus PAGE (secondary) | +0.010544 [0.001551, 0.017742] | +0.005181 [0.001388, 0.008531] |
| GROUP minus LINE (secondary) | +0.070381 [0.026889, 0.104075] | +0.075864 [0.051712, 0.098851] |

All682ZL/1575ITlines,5000/12676tailwords and43/45physicalgroups remain. Support:73/88informativepages across42/44groups (threshold20pages/15groups BOTH). All87/96pages retained. Primary gains are negative in5ZL/7ITgroups; contrary groups are not excluded. Secondary GROUP-minus-PAGE does not clear a .01 margin in both witnesses and cannot determine the primary finding. No tested line order is required: page/group laws are invariant to permutations of complete lines.

## Probability, verification and original failures

Within class z, each line density is product B_z(words) times product F_z(actual y/q edges). The original positive endpoint-balanced F preserves normalization. A single prior-weighted class sum is taken per line, page or group. All laws have identical full single-line marginals, so the new difference concerns cross-line dependence, not a changed local rule, lexicon, fitting budget or class prevalence. Original tail counts and identities are supplied; spellings, their lengths and flags are scored. Actual first manuscript words remain excluded.

Only one new owned numeric input pass per phase was used. The source is E1505 producer configuration, whose original failed audit remains unchanged. E1527 misinterpreted its saved full score as absolute, stopped before one completed row, and remains a closed failure. E1528 uses new registered passes and compares reconstructed absolute density minus its saved baseline to the original ratio score. Every original line invariant agrees within1.44e-14nats. No old native/verifier/pass was reopened.

Original1024 finite joint laws had exact normalization/common line marginals. New16exact schema pairs, deliberately wrong absolute-score rejection, class density reconstruction, role/fold/fit isolation and full JSON round-trip checks passed before input. The independent auditor used contingency edge sums and prequential class filtering rather than the producer’s direct cluster mixtures. All identities/fit fields and resampling indices agree; maximum float difference2.625e-12, below1e-8. Producer2.99s/69.8MB, auditor3.84s/68.2MB; both passes CLOSED. No transcription, annotation, protected data, image or external source was opened.

Freeze `1c481e39fa7a91174241cc5bb16d2db55768c509`. Protocol experiments/E1528_CROSS_LINE_PROFILE_SCALE_PROTOCOL.md and unchanged scientific design E1527_CROSS_LINE_PROFILE_SCALE_PROTOCOL.md; closure data/metadata/E1528_exposure_and_closure.json.
