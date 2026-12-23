# E2094 — Matching exact repeated shape inventories in four-word windows

## Observable

One strict E008 derived TRAIN pass per phase.
Use the original typed noninitial E1716/E2092
page and role streams in source order. Take
every consecutive four-position window within a
literal page and role. Preserve all dispositions
for every projection. The primary shape is typed
width with initial q and final y. Companion
projections are typed width alone, that primary
shape with original grouped width added, and
exact typed word. No other observations enter.

For each projection, retain exactly two distinct
labels each present twice. Register C for AABB
and BBAA, B for ABBA and BAAB, and A for ABAB
and BABA. The identifying letters name the same
two labels across all alternatives. All cases
with another occupancy profile remain in the
denominator and contribute zero to these counts.
The shared denominator is the number of all
eligible four-position windows per physical group.
It does not depend on which patterns appeared.

## Exact rival implications

Under independent draws from an arbitrary fixed
page-role distribution Q, all six orders have
the same probability. Their three classes have
equal mass. This stays true after averaging over
fixed or exogenous page-role streams with any
stable latent preferences. For a scalar retention
rate h in [0,1], a step keeps the last shape with
probability h or redraws from Q. Write c=1-h,
q and r for the probabilities of the two shapes,
and s=h+cq, t=h+cr. At stationarity the three
unnormalized class masses for those labels are

```text
C = 2 c q r s t
B = c^2 q r (q t + r s)
A = 2 c^3 q^2 r^2
C - A >= 0
C - 2B + A = 2 c h^2 q r >= 0
```

The inequalities survive arbitrary mixtures over
page and role, including different values of h.
They do not require the distribution Q or a rate
to be fitted. Dominant alternation can make C-A
negative; a preference for enclosing arrangements
can make the second expression negative. A
nonstationary eligible clock is also outside the
stated models. The selected metrics are necessary
and leave most general sequence laws possible.

## Decisions and safeguards

Pool window counts within each physical group.
Equal-weight physical groups with at least one
window, including groups with zero selected
two-by-two patterns. Per group calculate CLUMP
as (C-A)/all windows and CURVE as
(C-2B+A)/all windows. Report pooled counts and
all-window rates plus pooled conditional shares
of the eligible two-by-two patterns. The shares
are descriptive, and never substitute for the
fixed-denominator scores.

Before claiming a pattern require at least 500
windows in 20 groups and at least 60 eligible
two-by-two windows in 12 groups within each
witness. Use .002 per window as the practical
margin, 10^−9 arithmetic guard, 2,000 fixed
paired group draws and all single-group deletions.
Seeds 2094000 plus 1000 per witness, 25 per
projection in order JOINT, WIDTH, BOTH_WIDTHS
and EXACT, then one per contrast CLUMP, CURVE.
Both positive primary CLUMP tests indicate
CLUMPING, unless both associated CURVE tests
are negative, in which case label CLUMPING_WITH_WRONG_CURVE.
Both negative primary CLUMP tests show alternation
beyond clumping. A jointly negative CURVE
without a decisive joint main contrast is a
separate scalar-retention failure, never evidence
of a positive CLUMP. All mixed/support outcomes
and companion results remain explicit.

Qualify exact rational nil and positive retention,
deterministic alternation and enclosing motifs,
independent pattern enumeration and stream
traversal, and both full-size invented routes.
Verify integer census and current-only output.
240 s and 768 MiB, 1 MiB progress, 8 MiB decoded
result per phase. Preserve original partials and
retire unused phases after actual failure. Both
TRAIN passes close on completion. No native retry
or old result, raw, protected, image or outside
read. The test establishes no language, meaning
or historical direction.
