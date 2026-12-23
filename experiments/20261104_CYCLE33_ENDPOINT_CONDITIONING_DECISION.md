# Cycle 33 — Compare directions at matched observed glyph endpoints

E1231 found that exact line lengths explain little of the reverse
gain of POOLED_FULL. E1232 found a reverse gain with no word model
and an unresolved excess gain of the word model. E1233 decomposed
the word-free gain. Training edge frequencies contribute to
the interior score, with a group-weighted gain around .007 in both
views and a smaller pooled effect.

| Candidate | Distinguishing predictions | Decision |
| --- | --- | --- |
| Score glyph sequences conditional on exact endpoint pairs and lengths | If the directional word-model gain comes chiefly from modeling edge pairs, it should largely disappear when their values are supplied in both directions. If differences in how the two laws use the remaining sequence carry the gain, it should persist. The word-free residual controls for generic directional normalization. | Select. This changes the information the models must predict, unlike dropping selected score terms. |
| Supply the actual first and last word | An effect specific to first or last words could shrink more than an edge-pair effect. | Defer. Supplying the recorded cuts confounds an edge-glyph comparison with segmentation information. |
| Rerun a directional clock fit on shorter lines | Some lengths may show different gains. | Park. E1231 already removed length likelihood and this would mainly create a new subset without a distinct mechanism. |

Condition on the first and last two grouped glyphs of every line
and the full leaf's line-length vector. The original E1231 word
laws and the E1232 continuous control stay fixed. Keep both
directions on the same conditioning event under reflection.
Use a normalized likelihood ratio with the exact endpoint-event
probability. Handle overlapping pairs without imposing duplicate
constraints or dropping lines. Continue integrating all word
cuts and counts in the word model. For the continuous model
condition on the terminal pair using its finite two-glyph state
chain with the observed opening pair. This is a comparison of
fitted procedures and cannot establish historical reading direction.

Feasibility gate: qualify exact forced-glyph word kernels and
endpoint-event composition on exhaustive invented cases, including
a segment touching both fixed edges and overlapping pairs. Reuse
unrestricted E1231 word-length kernels for all interior spans.
Freeze CPU, memory and support gates after a bounded source-free
benchmark. Continue only if a tractable producer and an independent
audit both preserve the exact conditioning event. If two preparation
blocks cannot get there, park this particular comparison and name
the bottleneck. No payload opened by this decision.
