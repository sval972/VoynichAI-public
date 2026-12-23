# E1332 — Detailed sign choice beat the fitted last-sign adjustment

4 November 2026. Cycle 52 block 2. Freeze `316d6102dc`.
Outcome `FULL_CHOICE_ADVANTAGE`. Independent `AUDIT_PASS`.

## Plain-language account

We tested whether class differences in choosing the next sign can depend
only on the immediately preceding sign. The simpler model still uses
shared detailed two-sign context. It changes how much each class favors
an outcome using only the last sign. The two models use identical
stopping rules, agree outside the word interior and know the exact
word lengths.

The detailed class model led by .456 bits per line in ZL and .283 in IT.
Both ranges were positive under the frozen rule. This constrains the
tested last-sign adjustment. However, the last-sign model scored below
the fixed interior control on average, and detailed choice versus that
control remained uncertain. The result therefore leaves open whether a
better compact adjustment could explain the gain.

Next screen a rival that lets both preceding signs change the class's
odds independently. That asks whether a special rule for the pair is
needed beyond separate effects of the two signs. The 679 held-out
locations come from the same manuscript in both transcriptions, and
the fitting laws use annotated IT training material. No historical
operation, reading, or intermediate breakthrough is established.

## Frozen results

Effects are bits per held-out line with equal physical-group weight.

| Contrast | ZL mean and 95% range | IT mean and 95% range | Pooled ZL / IT |
| --- | ---: | ---: | ---: |
| Detailed choice minus last sign | .455678 [.237525, .687080] | .283150 [.011136, .658952] | .464643 / .148368 |
| Last sign minus fixed interior control | −.104190 [−.561243, .308713] | −.041222 [−.633713, .432462] | −.190359 / .026396 |
| Detailed choice minus fixed interior control | .351488 [−.029373, .695710] | .241929 [−.124298, .569271] | .274284 / .174764 |

Thirteen ZL and eighteen IT groups favored last sign over detailed
choice. All 679 lines and 43 groups were retained. The detailed-choice
minus ROLE endpoint reproduced E1331 in every group. Both new models
carry the E1331 detailed second-sign rule to isolate changes after two
glyphs in the same word.

## Verification and closure

The audit independently verified the fixed role weights, 198 fitted
last-sign vectors and 52 unsupported vectors with unit weights. The
largest fit took 174 iterations. Independent absorption, count, length
and scoring paths reproduced the results. An initial owned fixture
had no continuation after two signs and correctly failed the empty
support check. Adding eligible owned examples before any manuscript
reads left the scientific model and gates fixed. All 49 checks passed.

Producer time was 54.92 seconds and audit time 37.93 seconds. The
compressed numeric packets occupy 620,096 bytes. All twelve exact
derived TRAIN passes are closed. No original annotation source, raw
or protected material, image or external source was used. Weekly
allowance measured 48% used and 52% remaining. The secondary window
was unavailable.
