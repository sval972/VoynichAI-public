# E1270 — Does a line break change the second glyph law?

4 November 2026. Cycle 40 block 1 decision and protocol.

| Candidate | Evidence and decision |
| --- | --- |
| Physical paragraph START persists into a second glyph | Park. E955 verifies only literal marker presence. E037 shows a strict ZL support warning in its separate terminal-marker analysis. A missing marker cannot identify a verified paragraph interior. |
| A distinct line-break law reaches the second glyph | Select. E008 concerns first-word size. E1153 scores full lines under reset or literal carry. E1268–69 vary carry/mixture only among opening words. A direct matched-context comparison of first and second words on the same verified lines remains distinct. |
| Extra preceding-line lags | Park. E1212 lacked eligible three-line chains in ZL. E1269 leaves a strong baseline but gives no affirmative reason to search another lag. |

Reuse the exact E1165 EVA TRAIN frames and phase-specific E1190
readiness ledgers. One new pass per file and phase, eight total.
Four hash lookups miss bounded coverage. E1182, E1190, E1212 and
E1268 establish source lineage, previous exposure and closed scopes.
No raw, external, image or protected input. Preserve E1182 eligibility
and segmentation. Join exact conservative pairs as E1268. Require
221/1059 joined links. For each successor line use a pair of targets:
the second grouped glyph of the first word (BREAK) and of the second
word (SPACE). Exclude the pair if either word has fewer than two
glyphs or the line has fewer than two words. Preserve all dispositions.

The supplied context for each target is the preceding terminal-y
flag, opening glyph and word-length bin (2, 3, 4, 5+). The terminal
glyph is from the immediately previous verified line for BREAK and
the immediately previous word on the same line for SPACE. A shared
adjacency law predicts no predictive gain from supplying the break
label once those features are known. An opening-state law can
change the second-glyph law for BREAK. A positive result constrains
the observable reach of line position and can also arise from
different words being selected at the opening.

Fit both paired roles outside the target fold. The common prior
uses pooled context counts with a half-count per alphabet glyph.
Each role law adds four observations from that prior to its own
context counts. SEPARATE uses the observed role law. SHARED mixes
the same two laws with weights proportional to their sample sizes
plus four. This holds the component smoothing fixed and withholds
the target's role from SHARED. Retain a pair only when both role
counts are at least two off-fold for each of its two contexts.
Equal contribution from the two roles within every line. A strong
role comparison requires at least 100 retained pairs across 15
groups and at least 60 pairs with differing score vectors across
10 groups, in both witnesses. Otherwise UNASSESSABLE_BREAK_SUPPORT
and no score aggregates. Both models condition on supplied length
and the binary ending feature. Remaining context imbalance and
lexical role can explain an advantage, so this test does not
identify a causal state or physical writing order.

Score equal physical group bits per target with 2,000 paired draws,
seeds 1270000/1270001. SEPARATE_ADVANTAGE requires mean above .01
and lower range above zero in both witnesses. SHARED_ADVANTAGE
requires the opposite. Otherwise UNRESOLVED. Report separate role
gains as diagnostics and retain all excluded identities. No
refitting a margin, context or role after seeing results.

Check exact normalization and mixture identity, pair balance, role address, fold
exclusion, context support and both outcomes/receipt shapes on
owned cases. Auditor independently constructs forward links and
the off-fold count complement. Forecast under one minute per
phase and 16 MiB, caps 300 seconds and 16 MiB. Preserve any partial
and retire unused passes. E1269's related TRAIN exploration limits
novelty and independent confirmation.
