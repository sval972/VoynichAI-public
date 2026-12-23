# E1844 — Exact matching leaves Currier mismatch placement unassessable

## In plain language

A one-to-one change of sign names preserves the positions
where two equal-length words disagree. We asked whether
Currier A and B have different disagreement patterns
after supplying the word lengths, line positions and
the number of disagreements. A result could constrain
the idea that the two varieties differ only through a
fixed recoding of the same underlying word patterns.

There were thousands of word pairs, but almost none
had enough examples from both varieties in the same
fitting conditions. The test cannot distinguish the
recoding and different-word-pattern explanations.
Next test a different question with a measure that
uses all available adjacent triples.

## Frozen evidence

**CURRIER_MASK_UNASSESSABLE**. Agreed labels cover 39
physical groups. Six others are excluded. The primary
support gate requires 400 informative pairs in every
view. Pairs using an exact label adjustment were:

| View | Original pairs | Deterministic | Informative A | Informative B |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | 1,476 | 584 | 0 | 0 |
| ZL STA1 | 1,476 | 643 | 0 | 0 |
| IT EVA | 3,929 | 1,656 | 7 | 23 |
| IT STA1 | 3,929 | 1,812 | 7 | 32 |

The two challenger laws therefore coincide throughout
ZL. IT descriptive LABEL minus POOL gains are −.00047
and +.00030 bits per original pair, with ranges crossing
zero. Pooled literal forecasts beat the uniform mask
baseline descriptively. That shows no label-specific
advantage. Currier A also misses the location
calibration guard in every map. Keep the descriptive
estimates with their unassessable decision.

## Audit and closure

AUDIT_PASS, maximum delta 5.56e-16. Two E008 and two E1142
derived TRAIN passes closed. A planted rehearsal initially
missed the calibration guard. A larger invented fit with
separate invented test identities passed before freeze.
No raw, protected, images or outside access. Freeze
80e6d7aa42d924921d4a3e9490533b73bbfc1430.
[Protocol](../experiments/E1844_CURRIER_MISMATCH_MASK_PROTOCOL.md)
and closure.
