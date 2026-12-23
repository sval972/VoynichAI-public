# E2174. Earlier local vocabulary versus one-symbol redraw

## Plain-language summary

Words that return after a short interruption often resemble
the earlier spelling. We compared two ways to predict the
different word. One reused the spellings seen before the anchor
in a short span. The other changed one symbol of the anchor.
Both had the same fallback spelling model and used the same
amount of weight for the extra rule.

Neither rule predicted the actual words better across both
transcriptions. The earlier-word stock still gave too little
probability to one-symbol changes in both. The rule that redraws
one symbol went too far in IT. These are limits on the two tested
rules. The next question is whether the excess from the earlier
studies survives alternate recorded word boundaries where a
separator was uncertain.

## Frozen complete forecasts

Use original shape returns after exactly one differently shaped
word. Condition on the same returned shape and a nonexact
outcome. The fresh law is a complete fixed Q conditioned on
those two conditions. STOCK tries strictly earlier forms of
the same shape and role in the anchor's current and preceding
three original admitted lines, omitting the anchor spelling.
REDRAW makes a nonexact one-symbol change to the anchor.
Both use the same smoothing weight m/(m+4) for the same count
of m older stock occurrences. Both use FRESH alone when m=0.

| Complete score on active windows | ZL bits and group interval | IT bits and group interval |
| --- | --- | --- |
| STOCK versus FRESH | −0.186 [−0.349, −0.012], negative | −0.214 [−0.365, 0.008], open |
| REDRAW versus FRESH | 0.066 [−0.234, 0.457], open | −0.085 [−0.282, 0.140], open |
| STOCK versus REDRAW | −0.252 [−0.671, 0.041], open | −0.130 [−0.393, 0.130], open |

Full nonexact returns were 271 and 807 in ZL and IT. The
primary active panels retain 153 in 26 groups and 545 in 38.
They contain 39 and 110 actual one-symbol variants. FRESH
underpredicts their rates by 17.53 and 9.82 percentage points.
STOCK underpredicts by 16.20 and 6.72 points under the frozen
checks. REDRAW overpredicts by 9.61 points in ZL, open, and
20.10 points in IT, negative. In IT both active within-line
arms lose to FRESH. In ZL unfamiliar targets have zero observed
one-sign alternatives and identical STOCK and REDRAW scores.
The held group comparisons use equal group weights.

## Inference and audit

The result is OPEN_OR_MIXED. One specified older-stock weighting
and the matched unconditional redraw mixture give different
near-event rates and no joint full-score win. This test
conditions on actual nonexact shape returns. It leaves other
rules for local vocabulary and anchor changes open. No verified
reading or certified intermediate breakthrough follows.

Both phases used exact strict E008 once and closed their source
scopes. They independently selected older donors and computed
the masked probabilities. Independent output checks rebuilt
mixtures, group intervals and census. Maximum numerical audit
difference was 1.43 × 10⁻¹⁴, with 23.13 and 24.68 seconds of
phase compute. The original invented stock failed because
its i-run started the word. The initial fixture and failure
are preserved. The corrected internal-run fixture passed
before either actual read.

[Protocol](../experiments/E2174_CAUSAL_STOCK_OR_ANCHOR_PROTOCOL.md) ·
Closure
