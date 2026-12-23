# E2017 — Marked abbreviation expansions preserve flexible wrapping in this control

## In plain language

We laid out abbreviated words from a readable medieval
edition using a known wrapping rule. It carries a word
to the next line if that whole word would exceed the line
limit. We kept those breaks and replaced the abbreviated
spellings with their documented expanded counterparts.
We then checked whether any consistent set of sign and
space widths could still explain the original breaks.

Every expanded chunk remained possible, including
all 121 tested pairs when the two chunks had to share
their sign widths. The exact flexibility is much greater
than in a fixed-width benchmark. This intervention
produced no false exclusions of known wrapping. The result
only covers artificial layouts of these paired spellings.
It leaves the role of abbreviation and the original
physical layout of Voynich open.

## Frozen evidence

**ZERO_IN_SCOPE**, exact audit. Of the 3,929 attached
line events, 1,689 have all archived records accepted and at
least four words, and 2,240 contain an excluded record.
Across 124 retained original page event identities, 122
contribute 709 supported, changed chunks of 36 words apiece.
The run inventories retain 2,004 trailing records outside
full chunks. The original E013 accepted, excluded and
marked change counts reconcile exactly.

| Test | Denominator | Incompatible after marked expansion |
|---|---:|---:|
| Flexible additive widths and capacity per known wrapped chunk | 709 | 0 |
| First two supported chunks sharing one width vector, separate capacities | 121 pages | 0 |
| Fixed unit codes and zero gaps, descriptive benchmark on expanded spellings | 709 | 575 |

Three page events have too few chunks for the paired
comparison. All original layouts are constructed with fixed
unit sign widths and unit gaps, and every fit and strict
overflow is verified. A separate reflow of expanded forms
with the same construction also verifies those inequalities
at its own capacities. The zero-gap benchmark describes
a different fixed metric. It measures neither the original
known geometry nor a causal contrast by itself.

The primary estimated rate and the fixed group ranges
are exactly zero in this sample. A bootstrap interval
degenerate at zero does not estimate the chance of a
counterexample in other editions. This test cannot
identify a Voynich spelling change or its cause. No
independently confirmed intermediate breakthrough.

## Verification and next decision

Analytic outputs agree byte for byte at
`4e6be4db65ae59f1187446b362450db771c843f0e5665723f877f29d7a4353df`.
Output-only verification checked every constructed cut and
830 rational certificates per phase. Production took
551.27 seconds and the audit 207.39 seconds, both below
248 MiB. The full production timing exceeded its initial
one-to-three-minute estimate, while staying below its ten-minute
cap. Both new E013 scope passes close at
`afd2afde3d74ad20f637f17e73fe626a9096c309` with no input reread or
retry. No Voynich, raw edition, image, protected data or
outside source entered this study.

Park further variations on the wrapping calculation.
The earlier manuscript exceptions in E2015 remain exact
in their assigned geometry. The unresolved E2016 group
analysis stays closed. The next manuscript decision is
whether three emitted spellings per shared seed can meet
the exact-versus-near rates, and whether a rule forbidding
three mutually near spellings is adequate. The necessary
comparison uses the exact numeric products from E2010.

[Protocol](../experiments/E2017_HISTORICAL_WRAP_INTERVENTION_PROTOCOL.md) |
Closure
