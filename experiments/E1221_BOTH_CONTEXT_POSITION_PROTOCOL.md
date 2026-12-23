# E1221 — Does word-edge position help after supplying both sides?

Cycle 31 first comparison proposal. Freeze code, inputs and criteria
before opening new TRAIN payloads. See the
[candidate decision](20261104_CYCLE31_BOTH_CONTEXT_DECISION.md).

E1219 found a context-side change in the word-edge effect. E1220
did not meet the corresponding joint transport criterion. Test
whether the two preceding and two following glyphs jointly absorb
the edge-distance signal under an explicit normalized spelling law.
E1114 concerns a different cross-word remainder condition. None of
these exact scopes is reopened.

For target glyph c let l be the preceding pair and r the following
pair, with the two slots on each side in far-to-near order. Fit
P(l|c) and P(r|c) separately on the E1213 common interior window
with both distances in 3–7, including centers. For each side,
shrink its pair distribution conditional on c toward the same side's
half-count-smoothed marginal distribution with four pseudo-events.
Use a shared half-count-smoothed target prior P(c). The POOLED law
is proportional to P(l|c)P(r|c)P(c), normalized across target glyphs.
This is the conditional law of a model in which the two pairs are
independent given c.

START and END keep the pair laws fixed and replace P(c) by
P(c|position), separately for distance from the start or end. Use
four pseudo-events from P(c) per position and the same five strata.
Both clocks fit identical events. These alternatives add only a
position-dependent target preference, with no extra context or
parameters unique to one edge. Both distances use the supplied
word length. Compare only the E1213 positions where they differ.
If the two-sided law accounts for the tested edge signal, both
clock gains should be near zero. Positive gains can also reflect
missing interactions in the specified two-sided law. This does
not prove information beyond every four-glyph context model.

Use one pass per exact E1165 TRAIN frame and phase, with E1213
numeric readiness outputs for exact cohort verification only.
Frame hash history lookups missed the index. Reconcile E1165,
E1182 and E1213 exact identities, prior uses and closures. Preserve
the 2,137 lines, 86 groups, 3,108/6,808 differing targets, original
physical folds, units and exclusions. No protected text, raw sources,
external sources or images. No refit of E1213 or E1219.

Use equal physical groups and 2,000 paired draws, seeds 1221000/1.
A clock contributes if its mean over POOLED exceeds .005 bits per
differing glyph with positive lower bounds in both views. Report
BOTH_POSITION, START_POSITION or END_POSITION according to the
joint flags. If neither contributes, equivalence requires both
clocks' full ranges inside ±.005 in both views. Otherwise UNRESOLVED.
Retain the signed START/END contrast and all-tail contributions.
No interpretation of word meaning or writing direction.

Qualify finite normalized distributions, count identity, reflection,
unseen pair support, and independent score arithmetic on invented
data. Forecast under one minute and 16 MiB per phase, caps 600 s and
128 MiB. Preserve failures and retire unused passes. This draft and
its history checks open no input payload.
