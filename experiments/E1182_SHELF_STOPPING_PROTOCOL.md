_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1182 Shelf-compatible word stopping on TRAIN

Registered 3 November 2026 before new code or source reads. Cycle 23 block 1.
Cycle 22 finished with the local Izumo PDF and the repository locator. The

## Bounded decision

| Candidate | Different prediction and decision |
|---|---|
| Increasing word-ending hazard within a matched shelf cell | Select. Izumo sections 3.1 and 3.5 imply that the chance of stopping after emitting a fixed glyph from a fixed compartment increases or stays flat with word age. A stationary hazard is flat, and a free duration law may decrease. Evaluate predictive support for both distinctions. |
| Reproduce the exact 600-tablet fitted generator | Defer as a documentary replication. The repository locator has manifest links but has not pinned a revision or retrieved files. Paper Table 1 says the external fit includes f7, which is local VAL. The published inventory cannot become a local TRAIN predictor. |
| Recheck raw whole-word attestation or line wrapping | Reject. The paper already compares attestation against matched local nulls. E1165 covers a distinct composition mechanism and E1145 closes the tested wrapping law. Neither motivates a rerun. |

E1125/E1129 address selection and line count, E1153 tests cross-line carry,
E1176 tests exact word-successor prediction, and E1180/E1181 hide annotations.
None isolates the age dependence of the stop decision at a fixed emitted glyph
and preceding two-state context. This study evaluates that restriction with a
shared glyph law. It does not seek novelty for the general use of duration models.

## Sources and supplied information

Use the two derived E1165/v1 EVA TRAIN frames with their original group and
five-fold ownership. One fresh producer and auditor pass per file. Exact hashes
and scope in the freeze. SHA history returned unknown, then manual review
identified E1165/E1176/E1180 reuse and their exact old closures. Preserve both
witnesses, selection, original bytes, identities and recorded uncertainty.
Exclude all fit faces cited by the paper (f2r/v and f7r/v) and their complete local
groups from every fit and query. f2 is TRAIN. f7 is VAL and absent from these
frames. Record the published A-2 fit as documentary exposure, with no actual f7
body in this study. The fixed author alphabet is the sole source-derived model
choice. External inventories, examples, schedules and corpus summaries are not
fitting data.

Segment each source word by deterministic longest match over the paper's 23
units (`q cfh ch cph cth p sh ckh f k o t a d e s i l y r m n g`). In a separate
derived view exclude a whole line if any word cannot be segmented completely.
Retain excluded line identities and reasons. Keep all admitted lines and groups,
including negative cases. No alphabet expansion, retokenization or second filter
after effects. Condition on the entire first word and the original number of
remaining words in each line. Ordinary within-line boundaries carry the last
glyph into the next word. The first word supplies that glyph. Every later glyph,
boundary and word length is predicted, including the final stop. No paragraph
start or cross-line state is inferred. Results concern this fixed, supplied line
schedule and source selection. Group means are adaptive TRAIN evidence.

## Three proper laws

For all three rivals fit the same glyph distribution given the preceding two
states, with a half count for each of the 23 possible emissions. After emission
at positive word age k, predict STOP with a Bernoulli probability conditioned on
the pre-emission compartment and emitted glyph. This triple is the cell. All
fitting data come from the four other folds of the same witness. For each cell,
the CONSTANT probability is (total stops + 0.5)/(total visits + 1), with 0.5 for
unseen cells. Age bins are 1 through 7 and 8 or more, fixed before input. Add four
pseudo-visits per age bin with the cell's constant probability as their stop
proportion. FREE uses the resulting bin rates. MONOTONE maximizes the same
weighted binomial log likelihood with nondecreasing rates across these bins.
Fit via weighted adjacent pooling, audit via the min-max formula with exact
rationals. Both read the same supported observation population.

To define finite generators, force stop at age 65 in all three laws. Source
words have at most 64 EVA codepoints and therefore never reach this bound in
scoring. Each word is a normalized finite draw and the supplied number of
words sets line termination. Glyph smoothing has full support on the declared
alphabet. The monotone hazards can be represented by finite threshold weights,
with increments of the conditional stopping CDF and the remainder at age 65.
This is a family-level comparison with a fixed fitted law, without imposing the
author's 600-tablet capacity. A digital model with identical transitions and
hazards gives identical probabilities.

## Frozen evaluation

Before any scores, both views require at least 20 groups with at least 10
query events in supported cells and at least 600 such events overall. A cell
is supported when its fitting counts contain at least two age bins with at
least five events each. The readiness count does not restrict the scored events.
Gate failure means unassessable and retires unused passes. Score complete tail
words. Aggregate paired differences in bits per predicted unit per leaf, then
average leaves equally. Reuse 2,000 paired PCG64 whole-group draws for both
contrasts, seeds 1182000/1. Preserve pooled gains and all draw indices. For each
contrast, a positive criterion requires mean > 0.005 and lower range > 0 in both
views. Assess MONOTONE minus CONSTANT and FREE minus MONOTONE separately, with
their conjunction and negative results intact. Both may pass. A missed
criterion does not reject a class. The free comparison is a bounded test of
whether decreases buy predictive value in this particular fit. Fixed resampling
ranges omit fit and adaptive-history uncertainty. The two witnesses are related.

Check segmentation and independent event replay, shared glyph normalization,
positive Bernoulli probabilities, weighted monotone fitting against exact
min-max rates, branch and fold integrity, and supported/unsupported cases on
invented data. The two implementations must agree on every admitted/excluded
identity, fit count and rate, query line score, support gate and group/bootstrap
outcome. Float tolerances at most 1e-9 nats per line and 1e-10 bits per unit for
resampling summaries. No data-dependent retuning or rescue.

Local CPU expected below one minute per phase. Hard 600 s and 128 MiB output
cap, exclusive phase start receipts, checksummed artifacts per completed witness,
and original failure receipts with remaining passes retired. No old consumer,
protected corpus, images, external execution, or new remote source in this
experiment. After result, preserve negative evidence and choose the next
scientific action under the roadmap.
