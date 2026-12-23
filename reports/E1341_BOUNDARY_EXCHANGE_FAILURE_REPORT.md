_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1341 — Boundary exchange comparison stopped on a container-type check

4 November 2026. Cycle 54 block 1. Freeze `59b036f678`.
Status `FAILED_BEFORE_RESULT_EXACT_SCOPE_CLOSED`. Auditor retired unopened.

## Plain-language account

We prepared a test of a simple reversible rule. At each eligible word
boundary it exchanges the last glyph before the space with the first
glyph after it. The rule leaves the spaces and word lengths in place.
The planned comparison asked which version fits a common spelling law
better in Voynich and whether the same procedure favors the recorded

The producer stopped on a check that compared two different Python
container types. The historical reader stores a sequence as a tuple.
The exchange returned the same glyph sequence as a list after the two
exchanges, but comparing the list to a tuple makes the check fail.
An invented tuple reproduces the failure. The tests before freezing
checked the round trip on lists and missed this input representation.

No score or calibration result was saved. This is a software failure
and leaves the boundary exchange hypothesis untested. The original
code, failed receipt and input markers are preserved. The unspent audit
passes were retired under the protocol. The next block should screen
a different boundary mechanism using eligible TRAIN evidence, with
explicit checks for the source reader's actual container types.

## Verification and closure

The failure receipt reports an AssertionError and zero output packets.
The traceback points to the exchange round-trip assertion. E1265
constructs historical runs with tuple-valued word sequences. With an
invented historical-style tuple, equality of the recovered glyph
sequences holds after converting the recovered list to a tuple, while
the frozen assertion fails. This diagnoses the input-interface failure
without an additional manuscript input pass.

All 34 focused checks passed before registration. The failed producer
consumed its four authorized passes, two derived TRAIN frames and
two historical archives. The four reserved auditor passes remained
unopened. All exact passes are closed. No protected material, raw
used and 50% remaining. The secondary window was unavailable.
