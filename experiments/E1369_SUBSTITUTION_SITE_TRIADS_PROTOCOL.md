# E1369 — Do related words reuse the same substitution position?

Cycle 59 block 4. Freeze before derived TRAIN frame passes.

## Decision

Select a third-order contrast for the E1368 line clustering of one-edit relatives. A shared variable glyph position predicts an excess of same-position substitutions around a common anchor. Independent selection of relatives from the anchor's group-specific vocabulary predicts the anchor's baseline same-position frequency. E1348 uses exact repeats and E1159 uses an ordered predictive edit channel. E1368 counts pairs, not substitutions around a common anchor. Park a distance sweep and a replay of old composition sampling.

## Conditional comparison

Use the established E1165 strict TRAIN line population. Drop each line's first word, and use distinct exact EVA tail word types for this test. For each distinct anchor on a line, enumerate all unordered pairs of distinct other types on that line that each differ from the anchor by exactly one substitution. Equal length is required. If the substitutions hit the same position, the two nonanchor types are themselves one substitution apart. Otherwise they differ in two positions. A triangle counts once per anchor opportunity, with all dependent occurrences kept in the same group for uncertainty.

The baseline is uniform selection of two distinct one-substitution neighbor types of that exact anchor from its own physical group's tail vocabulary, regardless of line. Compute its exact same-position probability. This fixes the anchor and its available type pool and charges the chance that two relatives share a position under exchangeable selection. It is a conditional group inventory reference, using the original group's types including the target line. The FOCUS rival doubles the baseline odds of a shared position. The SPREAD rival halves them. Both preserve deterministic cases and model only this binary outcome, not complete words or chronology. Substitution sites can concentrate because of morphology, writing conventions, or transcription as well as a fixed-slot production rule.

Support requires at least 40 informative wedges and 25 informative anchor-line cases across at least ten groups in each witness. Informative means the anchor's group probability is strictly between zero and one. Preserve deterministic and excluded opportunities. On failure report support only. For each eligible group average log score per informative wedge. Average groups equally, with 2,000 paired group bootstrap draws and seeds 1369000/1. FOCUS_WINS requires both gains over BASE and SPREAD >.01 bits and positive lower endpoints in both views. Mirror for SPREAD_WINS. Otherwise UNRESOLVED. Report observed vs expected same-position rates descriptively.

## Exposure and audit

Two exact E1165 TRAIN frames bound to the prior manifest, one pass each per phase. No protected data, raw sources, images, retrieval, page reading or old verifier replay. The producer uses wildcard-indexed substitution buckets. The auditor enumerates substitutions directly against the group vocabulary, with independent rational baseline counts. Both validate line identity, fold/group placement, distinct types, and triangle/wedge geometry. Source-free tests verify probabilities on invented anchors and compare the two methods. Retain numeric group and support records only. Cap each phase at 60 seconds and combined results at 8 MiB. Preserve original partials and retire unused passes on error.
