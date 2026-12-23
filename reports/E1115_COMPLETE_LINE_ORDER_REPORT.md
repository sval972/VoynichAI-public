_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1115 — Fixed neighboring-line lexical affinity is not supported

26October2026. **COMPLETE_CRITERION_NOT_MET**; independent exact order/source
audit PASS. IT has a negative primary gain and an entirely negative TRAIN range;
ZL is inconclusive. This is not acceptance of line independence or topic absence.

## Plain-language explanation

**Question.** After keeping every line intact, does a rule favoring shared words
between neighboring lines explain their order better than a simple length rule?

**Approach.** Divide strictly consecutive training text into nonoverlapping
four-line blocks. Enumerate every permitted order of each block's complete lines,
keeping paragraph-marked lines in place. Compare uniform order, a fixed rule
favoring similar word counts, and that rule plus a preference for shared words.
Every probability is normalized over the same possible labeled-line orders.

**Finding.** The shared-word preference does not meet the criterion. IT loses
about .047bits per line against the length baseline, with its group-resampling
range below zero. ZL is near zero with wide uncertainty. The length baseline
also has negative average gains against uniform order, without a decisive range.

**Why it matters.** Earlier page/line concentration does not justify this extra
line-memory rule. The model expects substantially more interline lexical overlap
than IT shows. This closes one concrete version while preserving the possibility
of other topic, copying, language and production processes.

**Limitations.** The result conditions on the entire block inventory and observed
line boundaries, not a complete text-generation law. Four-line blocks discard
between-block edges and strict ZL has only19blocks. Word-count smoothness is not
all physical layout. The laws are reversal-symmetric and reveal no causal or
reading direction. No meaning, language or independent confirmation was tested.

**Next step.** Preserve this negative result. A different useful question is
whether the already fixed compact q/y model predicts genuinely unfamiliar word
remainders across fitting groups; assess existing prediction snapshots rather
than tune another line-memory coefficient, block size or recurrence statistic.

## Frozen laws and complete results

[Protocol](../experiments/E1115_COMPLETE_LINE_ORDER_PROTOCOL.md). Given labeled
four-line inventory, INVENTORY is uniform, LENGTH has weight2^(-D) and WORD_STATE
has weight2^(S-D). D sums adjacent absolute word-count differences, S sums
distinct literal unit-word types shared by neighboring lines. Every within-line
word/order/role/q-y relation remains unchanged; source identities remain distinct.
Marked paragraph-start/end positions are fixed. All admissible permutations,
including duplicate-content labeled lines, retain their probability mass.

Primary is WORD_STATE over LENGTH, equal physical-group gain per line. It needs

| Witness (EVA and STA identical here) | Blocks / groups | Variable-S blocks / groups | Primary group gain | TRAIN range | Pooled gain | LENGTH over INVENTORY |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| ZL | 19 / 12 | 14 / 9 | -0.000494 | [-0.080854, 0.072065] | 0.004654 | -0.036978 |
| IT | 251 / 38 | 209 / 37 | -0.046971 | [-0.074693, -0.020691] | -0.041936 | -0.031608 |

These are fixed-score whole-group bootstrap ranges, not calibrated historical
model probabilities. EVA/STA preserve the same literal-word equality here and
produce identical outcomes; they are not independent replications. Largest group
shares are3/19ZL (15.79%) and23/251IT (9.16%). All constant blocks, leftovers,
groups and negative outcomes remain in the ledgers and denominators.

| Witness | Observed shared-type edge total S | INVENTORY expected | LENGTH expected | WORD_STATE expected |
| --- | ---: | ---: | ---: | ---: |
| ZL | 31 | 27.666667 | 27.639499 | 33.437148 |
| IT | 464 | 466.500000 | 469.839741 | 539.884218 |

ZL's positive overlap excess does not replace its failed prediction criterion.
IT's observed overlap is slightly below both inventory/length references and
well below the fixed shared-word tilt. We do not select another coefficient,
reverse the test direction or search a favorable block/word subset afterward.

## Verification, preservation and exact scope

Eleven scientific fixtures pass, including exact normalization, length-only and
lexical positive/negative controls, duplicate-content identity, paragraph slots,
reversal symmetry, shared types versus repeated occurrences, disjoint blocking,
missing/source/group/protected barriers and bootstrap weighting.

Independent audit rebuilds original numeric/source/paragraph eligibility and
all chains/blocks from unchanged TRAIN records, matching E1108's frozen geometry.
It checks540labeled block views,6212orders,18636exact normalized probabilities
and16000bootstrap contrast draws. Shared words are counted by direct comparisons
instead of producer set intersections. No production analysis imports. The
programs share sources and declared equations; agreement is not a new witness.

Production1.66seconds/audit2.64seconds, CPU only, below600seconds/32MiB. All input,
code/audit/output hashes, exact densities, original line words/IDs, leftovers,
scores and exposure receipts retained. No new source/image/protected text,
installation, cloud, contact, publication or reset. Fixed whole-line-order law
grid CLOSED. No intermediate-breakthrough standard met.
