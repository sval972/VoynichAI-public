_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1956 - Independent draws better predict the identity of most repeat panels

## In plain language

The same-page model still makes too few repeats. We asked a
different question. Given that the same spelling occurs on two
lines, can a model tell which spelling it is? Two independent
draws make the commonest spellings more likely among the repeats.
A shared draw gives each repeated spelling its ordinary
one-position probability. The two alternatives use exactly the
same probabilities for an individual word.

The independent model predicts the repeated identity better in
three of the four comparisons. The fourth remains open. This
does not settle how the manuscript produced its repeats.
Independent draws still produce too few of them. The combination
of those results motivates testing whether the rate can rise
while the relative mixture of repeated spellings stays fixed.

## Frozen evidence

| Witness and fixed side | Shared over independent [group range], bits per repeat | Observed scored pairs | Expected independent pairs |
|---|---:|---:|---:|
| ZL heads | −.16938 [−.29057,−.03585] | 1,128 | 747.524 |
| ZL tails | −.25623 [−.39861,−.09734] | 1,128 | 904.719 |
| IT heads | −.06809 [−.19843,.08319] | 6,239 | 4,455.025 |
| IT tails | −.21089 [−.33814,−.04972] | 6,239 | 5,268.810 |

Reported probabilities are conditional on known equality
for the identity score. The expected count column uses the
unconditional independent probability, summed over all
eligible same-role compatible pairs in the same held
parity set. Each view uses 26 or 39 scored physical groups.
All support criteria pass, with 1,123–6,234 informative
repeat pairs. The panels share many underlying events.

At the exact same scoring event, local independent predictions
improve on matched other-group independent predictions in all
four panels by .05211–.19146 bits. Local shared also improves
on its other-group counterpart by .03932–.11701 bits. Both
local laws beat the uniform control. These diagnostics show
that the one-slot probabilities carry useful identity
information in the repeat target. They do not override the
open conjunction on dependence. Outcome
CONDITIONAL_REPEAT_IDENTITY_OPEN.

## Verification and next decision

Freeze ad612ec75edb52727171617681fb8981460d4bca.
All 366 literal panel-page dispositions and all 504 held page
parts reconcile with E1955, including familiar counts and
grammar odds. The two archives are byte-identical after
separate integer reconstructions of repeat multiplicities.
Native phases took 23.16 and 25.53 seconds below 157 MiB.
Two E008 TRAIN and two compiled DFA passes closed. No raw
text, images, outside source bodies or protected data accessed.

Two numerical routes in the first invented trial rounded one
stored score one last-place decimal apart. The failed audit
numeric conversion from exact probabilities for log scores.
It leaves all count reconstruction and scientific decisions
unchanged.

Actual familiarity, one real half, donor lines and the
knowledge that a pair repeated are supplied. The scores
overlap across pairs and the transcriptions are related.
No historical copying process, language, meaning or
certified intermediate breakthrough follows. Next calculate
whether a general equal-marginal pair law and a more
restrictive shared page probability model have enough
repeat capacity at unchanged squared relative identities.
[Protocol](../experiments/E1956_REPEAT_IDENTITY_PROTOCOL.md) |
Closure.
