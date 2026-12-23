_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1629 — Marked historical abbreviation changes the literal n run constraint

## In plain language

We examined the same historical words in abbreviated and expanded
readings. The accepted forms differ only at explicit abbreviation
marks. For each common letter we checked how often a run reaches
two and three consecutive copies. This is the same kind of
measurement we used for literal Voynich runs.

The expanded reading shows a shortage of longer `n` runs under
the fixed-continuation rule. The abbreviated reading almost
eliminates that shortage. The result clears the frozen effect
rule even after accounting for the fact that we examined many
letters. The audit agrees exactly. No letter crosses the rule in
the other direction.

This is a documented example of changing a run statistic by
changing how the same words are written. It does not identify an
abbreviation in Voynich or equate its typed signs with these
historical letters. The next manuscript test gives a word-order
comparison the full pattern of grouped piece widths.

## Frozen evidence

`MARKED_INTERVENTION_CHANGES_RUN_OBSTRUCTION`, exact `AUDIT_PASS`,
freeze `6522551713e967227695e312ccda2e717bcbcef8`. All 59,158
accepted paired words, 21,275 marked and 37,883 unchanged, and
4,068 original exclusions remain. Thirty of 109 observed
alphabetic codepoints pass the fixed paired-page support rule.
No normalization, case folding or grapheme substitution.

For `n` there are 13,079 abbreviated and 15,321 expanded runs on
the same 123 page events. Equal-page D changes from .077120401
expanded to .000019632 abbreviated. Abbreviated minus expanded
is −.077100769 with simultaneous interval
[−.085919622,−.068281916]. The common band half-width is
.008818853. No other codepoint meets the frozen crossing rule.
In the expanded reading 2,245 `n` runs fall inside changed spans
and 3,187 cross them. This is descriptive, as the edited spans
can change adjacent run boundaries as well as their contents.

This intervention removes an obstruction in the written abbreviated
form. It gives no evidence that these particular abbreviations
created the large positive Voynich literal `i` discrepancy.
Codepoints, editorial representation, manuscript source and support
remain different. No language ranking or certified intermediate
breakthrough.

Complete results byte-identical, SHA256
`5d040eb7cafaa2e419ed24d82418d64887ab39dea4de5b82391f1f5f8e879e09`.
Producer 11.81 s, auditor 11.74 s, under 263 MB. Two exact derived
historical passes closed. No raw edition, manuscript text, protected
