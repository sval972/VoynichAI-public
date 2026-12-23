# E1645 — Width-departure calculation stopped at the memory limit

## Plain-language account

We tried to measure how far the learned width probabilities
must move to make the observed single and doubled i rates
possible together. The small invented test succeeded.
The full calculation stopped after saving one transcription's
checkpoint. It exceeded the declared memory limit while
holding exact transfer lists. The second transcription and
the audit did not finish, so the width-change question remains
unassessed. We preserved the checkpoint without treating it
as a scientific result.

The earlier audited comparison already established that
unrestricted width choice can match both rates. The next
test asks whether a specific position-based rule can predict
width choices from the recorded line layout, using both
transcriptions and without the incomplete width-change output.

## Original closure

Freeze `9079d49e3f`. The producer consumed its one planned
E1644 derived TRAIN read. The only completed checkpoint is
ZL EVA. It reached the 512 MiB hard guard while preparing
transfer directions in the second view. The implementation
retained too many exact per-direction moves at once. The
small qualification did not exercise that memory footprint.
The original failure and checkpoint are retained. No
producer complete archive or audit exists. The unused
auditor pass is retired. Zero direct E008, protected, raw,
image or external reads. No retry or revised cap.
Closure
and [protocol](../experiments/E1645_WIDTH_DEPARTURE_PROTOCOL.md).
