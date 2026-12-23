# E1341 — Direct spelling versus a reversible exchange at word boundaries

4 November 2026. Cycle 54 block 1. Freeze before new input passes.

## Question and predictions

A recorded boundary may separate glyphs that belong to the words on
either side, or one endpoint on each side might belong to the other
word. Fit one direct spelling law and a rival with the same capacity
that undoes a fixed exchange. For every boundary between two words
of length at least three, swap the preceding last glyph and the
following first glyph. All swaps are disjoint and the rule is its own
inverse. Lengths, glyph inventory and spaces are preserved. The tested
rule never crosses run boundaries. No learned key, threshold search,
direction menu or encoding inference from pure word recurrence.

Both laws assign a proper full-sequence probability given all word
lengths. In the direct law, each word's first glyph uses the previous
word's last glyph or a start-of-run context. Later glyphs use the
previous glyph and a role for the transition. Distinguish first
interior transition, last interior transition, both when length two,
and intervening transitions. Both fits use the same off-fold training
rule, fixed half-count smoothing and uniform escape mass over unseen
Unicode scalars from E1338. In the exchange law, first undo the
exchange on every fit and scoring sequence, then use the same model.
The bijection within each length class supplies the change of
variables exactly. All glyphs are scored, including unaffected
positions. Length and run boundaries are supplied.

## Evidence and decisions

Use E1339's 679 shared Voynich TRAIN lines and its historical run
policy, separate readings and first-word omission. Each historical
reading is a known-writing orientation control. Applying the exchange
to those sequences makes the sign of the score contrast reverse by
construction and adds no independent evidence. The actual control is
whether the original readings clearly prefer the direct rule.

Calculate exchange minus direct held-out log score in bits per
glyph, with equal weight per physical group after dividing group
totals by scored glyphs. Use 2,000 central 95% bootstrap draws, shared
between readings of each corpus, with seeds 1341000 and 1341001.
Retain all groups and lines including those without an eligible
boundary. Readiness requires at least 100 changed boundaries and
20 groups with at least one changed boundary per reading. A changed
boundary has different endpoints and both lengths at least three.

Calibrate first. If both historical means are below −.02 and both
upper bounds below zero, evaluate the native prediction. Both native
means above .02 with lower bounds above zero support exchange under
this law. Both below −.02 with upper bounds below zero constrain this
version of exchange in Voynich. Otherwise unresolved. Report changed
and unchanged boundary counts and descriptive adjacent exact repeats
before and after the involution. These counts cannot rescue the
primary decision. A successful control covers one historical edition.

## Sources and verification

Four literal SHA history checks returned unknown within coverage.
Reconciled against E013, E1165, E1265, E1338, E1339 and E1340. No new
source or page request. Per phase one checksum-verified pass of each
E1165 TRAIN frame and the E013 alignment and conservative-run
archives. Prior passes stay closed. No raw, protected, image,
external or annotation input. Audit uses simultaneous original
endpoint replacement, independent fold subtraction, exact rational
glyph probabilities and scalar bootstrap replay. Expected under
30 seconds per phase, local CPU, 300 seconds and 32 MiB per phase.
Preserve original failures, retire unused passes and save aggregates.
