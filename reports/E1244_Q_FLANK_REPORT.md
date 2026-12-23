# E1244 — The original flank comparison stopped before saving an effect

## Plain language

The study was designed to compare a leading q when only the
previous word ends in y against the same word base when only
the following word ends in y. Both training inputs were read
and the producer reached the summary step. It then stopped
with a programming error before writing any effect results.
The experiment provides no estimate or directional finding.

The script called its entry point before Python had reached
the summary function. The imported-function tests did not
exercise that order. The original files remain frozen. The
producer's two used passes and the two unused audit passes
are closed under the no-retry rule. The next distinct test
will compare two earlier positions in the line and will add
an explicit check of the script entry point.

## Frozen failure

Freeze `0b0112817b`, `ORIGINAL_PRODUCER_FAILURE`. The original
producer recorded `NameError: name 'summarize' is not defined`.
The traceback locates the call in the outcome stage. The
failure receipt lists both exact derived TRAIN frame passes
and an empty output list. No audit started, no effect was
preserved, and no protected payload was accessed. No reading,
mechanism result or intermediate breakthrough follows.

See the [protocol](../experiments/E1244_Q_FLANK_PROTOCOL.md),
original failure
and closure.
