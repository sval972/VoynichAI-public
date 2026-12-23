# E1243 — Compare distal and short-context first-glyph prediction

Cycle 34 block 5. See
[the decision packet](20261104_CYCLE34_DISTAL_ONSET_DECISION.md).
Freeze the comparison and exact input passes before access.

Retain the original eligible E1165 derived TRAIN frames, E1182
grouped units and exclusions. Every noninitial word of at least
six glyphs is a target. Predict its first glyph. Fit five
off-physical-fold distributions separately in each witness.
The shared key is length, glyphs two and three, final glyph
and terminal role. The local model adds the preceding word's
last glyph. The fourth model adds glyph four. The full model
also adds glyphs five through the penultimate glyph.

Begin with a uniform distribution over the 23 grouped glyphs.
At each level combine the observed first-glyph counts for its
key with four pseudo-observations from the preceding level.
An unseen key uses its parent exactly. No refit, rate grid,
vocabulary filtering or change of target after scoring. Before
scoring require at least 100 targets in 12 physical groups
per witness whose full key occurs in their off-fold fit. Keep
all eligible targets in the score after support passes.

Primary full minus fourth in bits per original target, equal
physical group means, 2,000 paired draws with seeds 1243000 and
1243001. Both means above .005 and both lower bounds above zero
give DISTAL_ONSET_GAIN. Both means below −.005 and negative upper
bounds give DISTAL_ONSET_LOSS. Both ranges inside ±.003 give
DISTAL_ONSET_EQUIVALENT. Otherwise UNRESOLVED. Failed support
gives UNASSESSABLE_DISTAL_SUPPORT without probability scores.
Report fourth minus local and the amount of exact full-key
support. This is a held-fold comparison with supplied boundaries
and lengths. A gain constrains the short-context explanation.
It does not identify a word meaning, reading, or physical unit.

Use one exact pass per witness and phase on the established
derived TRAIN frames. Both frame hash history checks missed the
bounded index. E1182, E1205 and E1240 identify the same frames
and prior adaptive exposure. No raw, historical, image,
protected, external or reopened scope. Forecast under 45
seconds and 16 MiB output per phase, with caps of 300 seconds
and 32 MiB. Preserve partials and retire unused passes after
failure. The audit follows producer completion.
