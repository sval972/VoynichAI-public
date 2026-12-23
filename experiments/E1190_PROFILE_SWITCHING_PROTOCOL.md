# E1190 — Does a leaf's spelling profile change across linked lines?

Cycle 24 block 5. Registered before implementation and new numeric input reads.

## Decision

Select a test of the scope of the two spelling profiles that improved complete
text prediction in E1142. E1142 compared a leaf-wide profile with independent
line choices at matched single-line marginals. E1153 changed the first-glyph
context across line boundaries while keeping one profile per leaf. Neither tests
whether the profile can change across known links. E1118 concerned within-line
word classes. E1161's shared count result and E1171's dispersion diagnostic are
about count, not spelling. Reject more shelf offsets and park the failed E1189
quartet scope. No claim of external novelty.

## Frozen evidence

Use the 2,257 E1153 TRAIN prediction packets listed in its sealed output manifest,
and the exact E1151 TRAIN parameter bundle at SHA256
`8d82bb2b8d3bdf33e0ea0e392ccfb08d52699215535b4caad85548cdd2aa0fcf` as recorded in
the registration. Project only each line's identity, predecessor, unit count,
TRAIN role and two RESET conditional spelling log probabilities. From the
bundle project only view, fold and exact profile prior. Read one pass per file
per phase. Decompression decodes source containers, but no spelling, CARRY,
class labels or model row fields are used. Validate group/page/fold, disjoint
fit groups and consecutive same-page predecessor geometry. The E1153 and
E1151 studies remain closed. No rereading their input sources or evaluation
packets, raw text, protected data, images or fresh source acquisition. Exact
manifest and bundle history lookups missed the bounded index. E1142, E1151,
E1153 and E1180 establish the relevant prior scopes by manual review.

## Rivals and decision rule

Supply the line word counts and audited link geometry. Every rival uses the
same stored proper complete-spelling law conditional on count, and the same
prior pi on the two profiles from the off-fold fit. The common charged count
law would cancel in a joint comparison. No new fit or rate selection.

- LEAF draws one latent profile from pi for the entire group.
- IID draws a profile from pi independently for every line.
- SWITCH draws one leaf anchor from pi. Every conservative chain starts in that
  anchor. At each eligible link, keep the current profile with probability 7/8
  and redraw from pi with probability 1/8, including redraws to the same state.
  Conditional on the anchor, chains evolve independently. Never bridge a missing
  line, a page boundary or an excluded link. All three laws have the same
  one-line marginal. SWITCH becomes LEAF when no link allows switching.

Before scoring require at least 100 admitted links and ten linked groups in each
witness. Retain every line and group, including isolated lines. The primary test
requires SWITCH over both LEAF and IID by more than .005 bits per original glyph,
with lower paired-bootstrap bound above zero in both witnesses. Also classify
LEAF advantage if LEAF over SWITCH meets the same margin and interval criterion
in both witnesses. Otherwise report unresolved and retain all contrasts, including
LEAF minus IID. Use equal group weights, 2,000 draws and seeds 1190000 plus view
index. Preserve all signed group results. A SWITCH advantage would constrain
the scope of the useful spelling state. LEAF advantage would lower priority for
the fixed switching timescale. Neither establishes historical categories.

Use forward path sums over each chain and a separate backward continuation
recurrence for audit. Qualify with exact small-path enumeration, common
one-line marginal, no-link equality, order sensitivity and an underflow control.
Audit every group, conditional anchor likelihood, source identity and draw.
Expected local run under one minute and 16 MiB output, hard limits 600 seconds
and 128 MiB per phase. Preserve partials and close all passes without retries
or follow-up tuning of this rate.
