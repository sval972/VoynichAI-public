_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E156: White-input refusal does not survive every background shift

2026-10-02. [Protocol](../experiments/E156_background_refusal_protocol_v1.md), recipes, strata, [verification](../results/E156/v1/validation.json).

## Registered stress-control result

All 256 frozen outputs completed in 101.62 seconds. The paired model emits 56 characters on eight of 64 generated backgrounds with greedy decoding, and 67 characters on 12 of 64 with beam32. The strict empty-answer prediction fails. All amplitude-zero white controls still return empty answers, exactly preserving the earlier white-input finding.

| Model | Decoder | Letter-free cases | Nonempty outputs | Inserted characters |
|---|---|---:|---:|---:|
| paired | greedy | 64 | 8 | 56 |
| paired | beam32 | 64 | 12 | 67 |
| mispaired | greedy | 64 | 20 | 121 |
| mispaired | beam32 | 64 | 20 | 142 |


The grid contains four feature-time lengths, four background families and four amplitudes. The 16 white construction cases repeat four length-specific rasters deliberately; there are 52 distinct pixel hashes, not 64 independent drawings. Every construction has an empty reference and no inserted writing. CER is undefined for zero target length; character insertions and nonempty-answer counts are reported directly.

Paired failures occur only at amplitude64 in this grid: vertical shading and Gaussian noise each fail at all four lengths under both decoders. Beam32 also emits on two lengths for uniform gray and horizontal shading. The Gaussian construction has mean191/SD64 before clipping and rounding, so this is a strong synthetic shift, not a demonstrated ordinary-paper failure rate. No threshold or recipe is adjusted after seeing failure.

## Interpretation and limitations


The grid is exploratory and synthetic; it was chosen after white-input success. It does not certify genuinely uninscribed historical paper, unknown-script behavior, paleographic correctness or real-background prevalence. Random texture can accidentally resemble strokes, and the source/export conventions remain qualified. Neither model nor preprocessing was retrained; no new manuscript/native pixels or test text was opened.

Forty-two scientific fixtures, independent raster recipes, feature matrices, selected/empty-target sequence probabilities, all outputs and all aggregate strata form the verification. Raw pixels and PNG hashes are exact; independent eight-pixel mean reductions have a5e-15absolute tolerance as established in E154. The plot was visually inspected for readability. No same-model background threshold or training rescue is selected.

## Next step

Consolidate these controls in an additive internal methods edition, preserving every earlier manuscript. Then inventory manuscript-group identity and source-policy gates for a genuinely broader known-script training/evaluation design. Source2remains an exposed diagnostic, not a fresh development set. Independent paper/glyph review and closed sources must precede stronger claims.

## Plain-language explanation

We tested the reader on generated backgrounds that contain no deliberate writing. Some are white, some gray or shaded, and some noisy. We kept the reader's settings fixed.

It answers correctly with nothing on white input. But on some strongly shaded or noisy inputs it invents characters. The decoder that considers more possible answers makes this happen on more cases. So the earlier white-input success was useful but too narrow.

These are deliberately constructed stress tests, not a measurement of normal manuscript paper. They show that our current reader is still unreliable outside its practice conditions. Next we will collect the evidence into the research draft and plan broader, properly separated data before trying to improve the reader again. This does not identify Voynich sounds or meaning.
