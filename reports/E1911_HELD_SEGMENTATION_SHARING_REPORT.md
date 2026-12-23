# E1911 - Training chooses spelling alone and leaves sharing unresolved

## In plain language

Two ways of switching between spelling and the sign before a
space matched the word summaries at a previously chosen setting.
This time we chose the setting on other manuscript groups
before making predictions on the held groups. The setting
selected spelling alone every time. The two switching rules
then become identical and cannot distinguish sharing across
lines. Their held scores were worse than the before-cut rule,
clearly in one transcription. The component models had fit
the same lines used to choose the switching weight. Next
compare the weights when those training scores come from
groups excluded from the component fits too.

## Frozen evidence

**HELD_SEGMENTATION_SHARING_OPEN**, freeze
`2006bc88e1e672977e0932e91a7c16cc8ec400dc`. The probability
of BEFORE fitted at exactly zero in all five folds. Each fit
uses 29–37 ZL training groups and 30–39 IT groups, retaining
85–108 and 90–115 lines by the fixed hash rule. Held evaluations
retain 682 ZL and 1,575 IT lines in 43 and 45 physical groups.

| Complete score, bits per recorded word | ZL | IT |
|---|---:|---:|
| LINE, GROUP and SPELL | -1.04044 | -.98295 |
| BEFORE | -.81495 | -.89766 |

The LINE–GROUP and mixture–SPELL differences are zero for
every group. Against BEFORE the LINE point losses are -.22549
[-.35861, -.10948] and -.08529 [-.18943, .04409]. GROUP has
the same points and uses its independently seeded intervals.
Both mixtures retain the SPELL moment estimates from E1908.
Unfamiliar words are underpredicted by 4.20 and 3.65 percentage
points. Only IT count and recurrence meet equivalence.

The held groups never contributed to component or weight
fitting for their fold. The weight nevertheless uses predictions
of training lines whose cut targets also informed the
component fits. That calibration design selects one law
throughout, so this result does not adjudicate line versus
group sharing with two active components. The conditional
capacity at .25 in E1910 remains intact. The next test
changes the source of weight-learning predictions only,
while holding the outer evaluation fixed.
Physical word boundaries and language remain open.

## Verification and closure

AUDIT_PASS, maximum difference 6.09e-12. Verified the
fold weights and assignment of every group, E1910 component
scores and all same-law and mixed moments exactly. Verified
journals and output hashes. Producer 94.1 seconds, auditor
103.7, below 153 MiB. Both exact E008 TRAIN passes closed.
[Protocol](../experiments/E1911_HELD_SEGMENTATION_SHARING_PROTOCOL.md) |
Closure
