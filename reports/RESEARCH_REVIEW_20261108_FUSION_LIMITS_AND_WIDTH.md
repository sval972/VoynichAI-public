# Six-block review - Limits of the familiar-piece model

## In plain language

Joining familiar pieces is still the best of these spelling forecasts for
unfamiliar line endings. Adding a rule for similar neighbors helps a
little, but misses the target. Drawing the pieces without controlling
their lengths makes the endings too long. Drawing one piece from earlier
in the same line makes forecasts worse than using a global vocabulary.
These tests give any production explanation three concrete requirements.
It must account for width, unfamiliar endings and local similarities
together. There is still no verified Voynich reading.

## Decisions

- E1862 keeps the spelling benefit under a matched local edit law.
  The pairing gain is small and adjacent edit rates remain too low.
  Keep the tested local rule as a measured partial contribution.
- E1863 separates complete scores into width and spelling. Free
  empirical draws still beat the plain and contiguous-sequence
  references, but their novel-final gain is about one bit below
  separate width conditioning. Mean ending width and novelty fail.
- E1864 favors global familiar words over two exact outer-piece
  donor rules. The immediate donor performs better than a diffuse
  same-line bag and overproduces exact matches to the predecessor.
  Park further variants of those donor rules.
- E1865 is the next bounded experiment. It asks whether the existing
  line context predicts width by compensation, at matched page and
  word count and on the same pairs in EVA and STA1. It compares the
  last and penultimate slots before committing to a new width law.
  Both owned phases passed after a column-index correction retained
  with its original source-free failure.
- Keep the native space inverse parked while known physical truth
  is scarce. Use TRAIN and known answers for design. The earlier
  reused EVA result remains excluded from TRAIN design.

If width compensation passes, test whether it improves forward
prediction once the supplied final-width information is removed.
If it misses, use the measured directions and uncertainty before
considering a particular component-length law. No retuning or
source acquisition follows merely from a negative result.

[Local pairing](E1862_FUSION_WITH_LOCAL_EDIT_PAIRS_REPORT.md) |
[Forward width](E1863_FUSION_PREDICTS_WIDTH_REPORT.md) |
[Donors](E1864_LOCAL_FUSION_DONORS_REPORT.md) |
[Width allocation protocol](../experiments/E1865_WIDTH_COMPENSATION_PROTOCOL.md)
