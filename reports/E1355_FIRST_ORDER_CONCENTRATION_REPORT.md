_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1355 — Single-step transition counts retain repeat concentration

4 November 2026. Cycle 56 block 5. Freeze `227287f31f`.
Outcome `CONCENTRATION_RETAINED_AT_ORDER_ONE`. Independent `AUDIT_PASS`.

## Plain-language account

The previous reference reproduced Voynich's excess of within-line
repeats when it received each line's exact two-step transition
counts. We asked whether it needs that much information. The
new reference preserves only the counts of adjacent character
pairs, including pairs that contain spaces, together with the
same first and last two characters as the earlier reference.

The observed excess fell inside the new reference ranges in
both readings. It was also within one repeat per 1,000 pairs of
both medians. The stricter two-step counts were therefore
unnecessary to retain this particular concentration residual
under the registered comparisons. The raw repeat rates also
fell inside the new ranges, as a descriptive check.

The single-step reference still receives actual per-line transition
counts. It leaves the origin of those counts unexplained. The
comparison concerns two related transcriptions and finite cohort
ranges. It does not establish equivalence, a complete generator,
a historical writing rule or an intermediate breakthrough.

Next screen a production comparison that predicts the distribution
of transition counts across lines, rather than receiving the actual
counts. Compare whether variation specific to each line or a shared
group tendency better explains a joint glyph, spacing and recurrence
prediction. Check E1142/E1143 and the parked E1174 design before
selecting a distinct feasible law. Preserve all prior scopes.

## Frozen evidence

Equal physical-group means per 1,000 unordered tail pairs,
including unequal-length pairs. The range is the central 95%
of 39 first-order cohorts.

| Reading | Measure | Voynich | First-order median and range |
| --- | --- | ---: | ---: |
| ZL | Raw exact repeats | 9.276 | 10.322 [7.618, 12.249] |
| ZL | Group vocabulary reference | 8.226 | 9.016 [7.092, 10.377] |
| ZL | Concentration residual | 1.050 | 1.235 [−.440, 3.208] |
| IT | Raw exact repeats | 9.843 | 9.999 [8.750, 12.228] |
| IT | Group vocabulary reference | 8.585 | 9.064 [8.356, 10.148] |
| IT | Concentration residual | 1.257 | .969 [−.493, 2.021] |

Both support gates passed. The residual varied across cohorts in
41/43 ZL groups and 44/45 IT groups, covering 18,211/50,673
pair opportunities. All groups and 18,267/50,679 opportunities
remain. The raw and group-reference measures were descriptive.
Separate medians do not have to subtract to the median residual.

## Verification and closure

All 88 focused checks passed. A fully enumerated toy reference
matched the number of distinct strings produced by both exact
samplers. An invented timing check covered 4,000 draws per
sampler. Both phases verified the original edge characters,
all single-step transitions and all 2,257 observed identities.
The independent replay reproduced all 88,023 sampled lines,
390 fold and cohort sample hashes and the aggregate packet
byte for byte. Producer and audit took 56.80 and 72.15 seconds.
Each compressed packet is 111,845 bytes. Four derived TRAIN
was 51% used and 49% remaining. The secondary window was unavailable.
