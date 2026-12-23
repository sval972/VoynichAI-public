# E1371 — A shared substitution family versus redraw and exact spelling

Cycle 60 block 1. Freeze before reading the two TRAIN frames.

## Decision

Select a proper conditional production law to test the within-line concentration of one-edit forms found in E1368. One explanation shares a local family through the line. A redraw explanation supplies the same families independently to each word. An exact-spelling control shares one spelling instead of its substitution neighborhood. E1133 and E1159 use prior observed words as donors. E1348 matches exact-repeat pairs and studies triples, while E1142 shares broad spelling profiles. None compares a reversible one-substitution family with redraw and exact-spelling sharing at equal one-word marginals. Park further position tilts and historical source acquisition for this block.

## Laws and prediction

Use strict E1165 EVA TRAIN. Drop each first word and supply the number of tail slots. In every original fold, fit a categorical spelling base π from tail-token frequencies outside the fold. The same fold-specific vocabulary defines a proper projected alphabet for all rivals. A slot is independently UNKNOWN with fixed probability 1/10, identical under all laws. UNKNOWN hides the literal held-out spelling and gives no evidence about the line family. Known slots retain the literal word. Predict the projected tail at the supplied slot count. Conditional mask costs cancel in all contrasts. Keep lines with zero or one known slot.

Construct an undirected graph on fitting word types linked by one equal-length substitution, including all positions, no insertions or deletions. Define T as the Metropolis-Hastings transition from the current word, proposing uniformly from its neighbors and accepting to preserve π. Isolated words stay put. For an anchor a drawn from π, the family component gives each known word probability 3π/4 + T(a,word)/4. EDIT shares a single a for all known words of a line and integrates it. REDRAW uses a fresh a per word and reduces exactly to π. EXACT shares a line anchor with the same mixture formula and replaces T with identity. The graph, strength and conditioning are fixed. Both shared laws and REDRAW have the same marginal at each projected slot. The models are exchangeable within the tail, and neither supports direction or predicts unprojected spellings.

Before primary scoring require at least 60% of original tail slots known, at least 1,000 known slots across at least 25 groups and at least 100 lines with at least two known slots, in each witness. On failure report support only. Evaluate complete projected-tail log scores in bits per original tail slot. Use equal physical-group means and 2,000 paired group draws with seeds 1371000/1. EDIT_WINS requires EDIT over REDRAW and EDIT over EXACT both >.01 and lower bounds positive in both witnesses. Mirror for EXACT_WINS and REDRAW_WINS. Otherwise UNRESOLVED. This gate controls whether to spend work on a recurrence generation test. Keep all comparisons even if none wins.

## Verification and access

Exactly two E1165 derived TRAIN frame reads per phase, phase caps 60 seconds and 16 MiB combined outputs. Verify full original identities, outside-fold vocabulary counts, kernel row mass and detailed balance. Compare sparse joint integration with a sequential posterior calculation and check exact rational invented-line densities and single-slot marginal equality. Retain fit graph sizes and numeric records with original identities, without spelling outputs. No generated lines, raw, protected, external, image, page-reading or old verifier replay. Preserve failures and close remaining passes on error.
