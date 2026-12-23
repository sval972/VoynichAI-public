# E1468 — A reversible one-sign move at the end of a line

Cycle 79 block 2. E030 and E046 constrain spelling at line
ends. A fixed edge-move mechanism writes an ordinary word
by moving its first sign to the end, or its last sign to
the start, only in the final slot. Direct writing retains
the original start. All three preserve literal length, sign
multiset and the complete circular sign order. E049 tests
sorting, and E1341's closed partial concerns an exchange
between words. This test does not use either old grid.

Use the separate E1165 literal TRAIN frames. Fit all interior
word occurrences from the other physical folds. Represent a
circular order by its unique set of rotations, keeping
periodic surface spellings once. Conditional on that set,
the common ordinary-word law gives each phase its off-fold
occurrence count plus one half, normalized over distinct
rotations. DIRECT uses the recorded phase. FIRST_TO_END
evaluates its inverse, moving the recorded last sign to the
front. LAST_TO_FIRST uses the opposite inverse. Each is a
normalized distribution on exactly the same rotation set.
No prediction of the set, a word's length, or the layout.

Use each line's final word as target and its penultimate
word as the prespecified interior control. Preserve every
line and both target identities. Supported words have at
least three distinct phases and at least four interior
occurrences of that orbit in at least two off-fold physical
groups. Keep all unsupported and score-tied targets in the
records. Each witness and role requires at least 120
supported targets in 15 physical groups. Otherwise stop
without aggregate scores.

Equal-group bits per supported target, 2,000 paired group
draws, seeds 1468000/1468001. A directional comparison wins
when the mean gain exceeds .01 and the lower bound exceeds
zero in both witnesses. In the penultimate control DIRECT
must beat both moves. If that check fails, CONTROL_MISSED.
On final words, DIRECT_ADVANTAGE, FIRST_TO_END_ADVANTAGE or
LAST_TO_FIRST_ADVANTAGE requires the named law to beat both
rivals. Otherwise UNRESOLVED. No phase search, partial move
mixture, or post-hoc subgroup rescoring. Scope is recurring
circular orders and these exact obligatory moves. A result
would constrain the observed choice of starts and ends,
without identifying a historical sign or meaning.

Four exact derived TRAIN passes. No raw, image, external,
protected or prior numeric archive access. Audit alternate
rotation construction and fold pooling, rational phase
probabilities and independent group bootstrap. Owned checks
cover inverse, period, normalization, source isolation and
output envelope. 90 seconds and 4 MiB per phase. Preserve
failures and retire unused passes.
