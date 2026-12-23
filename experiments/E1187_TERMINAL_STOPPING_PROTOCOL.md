# E1187 — Does the last word have a separate stopping law?

Registered 3 November 2026 before new analysis or input access. Cycle 24 block 2.

## Bounded decision

Select terminal stopping because the published shelf uses the observed line word
count only to truncate output after that many completed words. Its compartment
and age law has no special last-word state. A competing rule changes stopping
odds once just one word remains. This prediction uses the manuscript directly.
Reject refitting the E1182 age shape and E1183 glyph context. Defer depletion
because a manuscript test needs a defensible inventory and replenishment rule.

E1140 tests the first word against the remaining body. E1145 wraps full words and
tests first-word excess. E1153 tests state carry across lines. E1134 holds last
words fixed and tests aligned interior words. E1159 and E1176 compare lexical
predictors. E713 tests fine boundary ordering. These findings inform the design
but do not test this conditional terminal stop factor. No external novelty claim.

## Frozen comparison

Use only the exact E1182 E1165 TRAIN frames, same projection and exclusions, one
producer and one audit pass per witness. Both source-history lookups returned
unknown coverage. Manual review establishes the prior E1165, E1182 and E1183 uses
and their consumed passes. This new comparison excludes external fitted f2/f7 and
uses no source stock, protected, raw or image content. Keep both witnesses separate.

As in E1182, give the first word and remaining word count K. Predict every glyph
and stop bit, including the last word. Both rivals use the same E1182 off-fold
glyph probabilities and monotone hazards. Given a baseline hazard h, apply the
odds multiplier exp(delta). GLOBAL fits one delta. ROLE fits one delta each for
BODY and LAST. LAST begins when the remaining count reaches one and cannot use
actual word length. Fit offsets on the same fitting groups as the shared base
by maximizing Bernoulli log probability minus delta²/4, independently per
offset. Use fixed bracket [−32,32] and 60 bisection steps for the gradient root.
Forced stopping at age 65 remains unchanged. No tuning or calibration on queries.

Before scoring, require in each witness at least 600 LAST query events and 20
groups with at least 10 such events for which the same fitting cell and age bin
has at least 5 BODY and 5 LAST visits. On failure, report support without scores.
If both pass, score all events with equal physical group weight. The primary
contrast is ROLE minus GLOBAL. Use 2,000 paired group bootstrap draws with seeds
1187000 plus the view index. The criterion is mean gain > .005 bits per predicted
unit and lower bound > 0 in each witness. Preserve all signed group results.

A pass separates these fitted conditional laws and makes terminal stopping a
production constraint to explain. Selection, line space and other local model
misspecification can also produce the effect. A miss deprioritizes this fixed
two-offset model, with neither a general equivalence claim nor a manuscript
mechanism identified. E1186 remains a documentary calculation.

Use E1182's independent replay and rational monotone-fit audit. Audit word-role
assignment by counting future stops, offset fitting by a separately implemented
bracketed solver with aggregated exact event totals, direct log-odds scoring,
and all draws by the reference sampler. Test role assignment, null symmetry,
finite one-sided fits and law normalization on invented data. Forecast under
one minute and 16 MiB total. Cap each pass at 600 seconds and 128 MiB output.
Preserve all partials, close consumed and retired passes and do not retune.
