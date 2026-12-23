# Cycle 42 — Reuse and the positions of glyph changes

## Plain language

In the common set of comparable spacing alternatives, the
historical whole-word advantage over Voynich was much smaller
than it was across all cases. The result limits what that
spacing benchmark can tell us about the writing system.

We then asked how a model should allocate a fixed probability
of reusing an earlier word. Giving more weight to repeatedly
seen words or to recently seen older words did not reliably
improve on equal weighting across both transcriptions.

For pairs that differed by one glyph, a rule favoring interior
changes made predictions worse. A rule favoring edges did not
reliably improve on the spelling model. Among two-change pairs,
that model already expected nearly as many adjacent changes
as observed. These tests supplied the number of changes.
They leave open whether similar words occur more often near
each other than the spelling model predicts.

## Six blocks

| Block | Evidence and decision |
| --- | --- |
| 1, E1281 | Matched relocation difficulty leaves historical differences of about .01 bits, inside the prespecified margin. |
| 2, E1282 | At fixed reuse mass, frequency weighting does not beat both type and lexical alternatives across witnesses. |
| 3, E1283 | Recent-first rank among older types gives no reliable improvement over equal weighting. |
| 4, E1284 | Fixed interior preference lowers single-substitution scores in both witnesses. Edge preference remains unresolved. |
| 5, E1285 | Unadjusted spelling accounts for most observed contiguous two-change counts. Neither tilt reliably improves the score. |
| 6, review | Close these exact conditional and ranking comparisons. Shift from placement within supplied edit events to the frequency of such events. |

## Next cycle

Check a new matched-target comparison of one- or two-substitution
events for immediate and two-back donors. Use only targets
whose two donors have the same grouped length as the target.
Score every eligible opportunity, including exact repeats and
more distant spellings. Compute both expectations under the
same stopped-word distribution conditional on length and the
actual immediate boundary context. A local edit mechanism
can predict an excess of near-donor matches after accounting
for ordinary spelling. A shared vocabulary explanation can
produce similar residuals at both distances. Audit overlap
with E022, E1207–09 and E1159 before registration. If support
or exact probability computation cannot be qualified, park
the design and select a different production question.

No intermediate breakthrough or reading is certified. Weekly
core measured at 43% used and 57% remaining. No secondary
window was reported.
