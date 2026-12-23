# E1202 — Does the position gain generalize to deliberately withheld spellings?

Cycle 27 block 2. Registered before implementation and new TRAIN access.

E1198 and E1199 found that exact word position improves prediction relative
to a pooled pair table. E1201's matched-budget historical control still showed
the opposite sign. The native fits could nevertheless depend on having seen
the complete word spelling elsewhere. Test transfer to spellings deliberately
absent from every fit. E1176 tested predecessor-specific lexical counts,
E1140 tested first-word state, and E1195 compared representation on matched
letters. None withheld complete target spellings from a position-law fit.
Reject another native age setting and defer more historical benchmarks.

Use only the same two E1165-derived TRAIN frames, one producer and auditor
pass per view. Exact hash history lookups missed the index. Manual review
establishes E1165 and closed E1182, E1195 and E1198 scopes. Keep the original
physical folds, all exclusions, E1182 grouped units and the supplied first
word. Use the E1182 full-line admission rule. Score only later words and
retain both witnesses separately. No protected data or other source.

Hash every exact tail word's EVA spelling using SHA256 with prefix
`E1202-spelling-v1` followed by a zero byte. Withhold the whole spelling type
if the first digest byte is below 64. A type is either withheld everywhere
or allowed everywhere. No fitted grouping, data-dependent selection, or
mask retries. For every fold fit only allowed tail types in the other physical
folds. Use only interior events, so neither a withheld type's spelling nor
its boundary states contribute. Match E1198's priors and four laws exactly
within this reduced fit. Score each query at ages 3–7 with common other factors.
Keep both withheld and allowed outcomes, never fit either query set.

Before scoring require 600 target-position withheld glyphs, and at least 20
physical groups with ten such events, in each witness. Require fitting words
from at least ten groups per fold. The primary contrast is AGE_SEP minus
POOLED_FULL on withheld words, in bits per all glyphs of those words, with
equal physical-group weights. Use 2,000 paired draws, seeds 1202000 plus view
index. Mean >.005 and lower bound above zero in both views gives
`POSITION_TRANSFERS_TO_WITHHELD_TYPES`. Otherwise report a miss. Record all
fixed contrasts, held and allowed subsets and zero-target groups. This is a
restricted score on selected observed word outcomes. It is not a conditional
likelihood normalized over the hash-selected spelling set. A pass shows the
advantage does not require seeing the exact spelling in these fits. A miss
cannot isolate loss of exact types from the smaller fitting sample.

Qualify hash invariance, whole-type removal, event counts, common factors and
support logic. Audit independent word replay, fit counts, scaling and score
and bootstrap calculations. Forecast under one minute and 16 MiB output,
hard caps 600 seconds and 128 MiB per phase. Preserve partials and close all
passes without retries, variants or favorable subsets.
