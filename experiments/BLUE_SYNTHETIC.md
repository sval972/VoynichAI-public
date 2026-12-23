# Independent exercises after header stop | 21 December, before fits

The [one-pixel header check](BLUE_AREA_OPPORTUNITY.md) refused. No study, color read, native word features, alternative subset or request. Use the **entire** text-opportunity geometry (28 leaves, 19 sheets, seven gatherings) in the stand-in exercise. Keep every IT/ZL mask, sheet, split, hand, order and line geometry in the count-only exposure with SHA256 2a8b1a7ac69bfdd29636382f2b1a5662d0f2b008571b26a76448d244e9e1ff53. Replace every usable word by a generated form. One observation is a signed leaf contrast.

## Drawing mechanism

40 independent seeds per arm, cases indexed 0–39, SHA256 of blue-control-v1 with mechanism, index and stream (latent, IT or ZL) separated by pipes. In ascending leaf order, recto before verso, draw independent fair latent signs per face. Generate an extra independent normal per leaf and independent N(0,1) style effects per gathering and hand. Define t as the recto minus verso difference in signs, divided by two. Define g as the difference of log(1 + mean usable count across witnesses) between faces, standardized over leaves to population SD 1. Style is the sum of gathering and hand effects. Synthetic signed targets are 0.05 times the following, clipped at ±0.9. Same targets in both views.

- Plant uses t + 0.10 noise.
- Noise uses the normal alone.
- Style uses style + 0.20 noise.
- Geometry uses g + 0.20 noise.

For each face independently draw a word at each intact ordinal. With probability .34 insert one of two special equal-shape words indicating latent sign, flipped independently with probability .08 IT or .16 ZL. Otherwise draw uniformly from 64 background identities and choose a width family with probability n/(n+40) for the longer, n being this face's usable count in this view. All mechanisms have this same text structure. Only the plant links paint to the sparse two-word signal. This is a large-effect sensitivity exercise. No fitting to match manuscript vocabulary.

## Fixed computation

Encode gathering, recorded hand, variety and split by indicators. Physical order uses leaf ordinal. Include recto minus verso P0 line count, usable token count, total usable character count, interruption marker count, usable / original slots, and proportions of usable tokens first, interior and last at original indices. Standardize continuous columns by fitting sheet weights, constant columns zero. These and the indicators form one block. Second block is the difference of relative histograms of first sign, last sign and width capped at eight. Shape denominator includes all usable words. Third is the difference of square roots of relative frequencies after restricting each side to training vocabulary (zero vector if empty). Evaluation-only coordinates contribute nothing. Center each linear block by weighted fitting mean. Divide each centered kernel by its fitting weighted mean diagonal or use zero for a constant block.

Use additive blocks 1–2 versus 1–3. Each fitting sheet has weight one split evenly among its leaves. Weighted ridge penalty one with free intercept. Hold out one sheet at a time, repeat from scratch for each single sheet deletion and for holding out whole gatherings. Compare mean squared errors giving each evaluation sheet one vote. Report (base − full)/base, positive only with nonzero baseline. Direction diagnostic compares sign including a separate tie count when either is zero, no credit then. Pass each view at ≥10% relative reduction on all sheets and strictly positive under every deletion and under gathering holdout. Both views must pass together. Require ≥32/40 joint hits for plant and ≤2/40 joint calls per rival. Report Wilson 95% simulation ranges. Archive predictions and omitted-sheet results. Check direct independent feature generation and linear solution, held substitutions, empty vocabulary, orientation and ties. No rescue if inadequate.

## Color proxy on inventions alone

Standard RGB HSV on integer channels, [190,260) degrees, saturation ≥.25 and value ≥.20, square root of count / total then recto minus verso. Check all boundaries and two independent implementations, synthetic masks of known area at 128 square, fixed JPEG quality 75 and chroma subsampling 2, shadows, paper tint and tiny objects. No native decoding. No interpretation as a flower grade.
