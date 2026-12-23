_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Terminal-y placement run stopped at the archive size check

4 November 2026. Cycle 75 block 3. E1447 frozen at `5e9a469e3d`.
ORIGINAL_OUTPUT_CAP_FAILURE. No saved outcome or auditor result.

## Plain-language account

We tested whether the association between a word ending in `y`
and the next word starting with `q` survives when the preceding
word's spelling is held fixed apart from its terminal `y`.
The reference was to redistribute the recorded `y` endings
among matching slots while holding their number fixed. The
owned examples passed checks against exhaustive counting.

The producer opened both registered training archives and
reached its output check. The report and detailed records were
too large for the 4 MiB limit. The run stopped before writing
scores or support results. This leaves the scientific question
unassessed. The earlier results on q placement and the
two-sided support failure remain separate.

## Original failure and closure

The first failing line was `tools/E1447.py:175` in the
original producer:

```text
assert len(json.dumps(result)) < CAP
AssertionError
```

The projection retained a repeated base digest for each
junction as well as the full stratum ledger. I checked the
probability calculations on owned examples but omitted a
full-size serialization check. The producer did not record
the measured output size, so the original record supplies the
exceeded limit but no exact byte count. It supplies no
recoverable in-memory scores or support counts.

Both producer frame passes are consumed. The original failure,
source journal and start receipt are retained under E1447.
The two unused auditor passes are retired. No protected,
image, raw or external access occurred. The frozen cap,
registration and implementation are unchanged. The exact
test is closed. No result meets an intermediate breakthrough
standard.

## Next decision

Screen a distinct predictive question. Can a model trained on
other folios predict terminal `y` before `q` for preceding
spellings absent from its fitting folds? A shared boundary
cue predicts that the gain carries to unfamiliar forms.
A memory law tied to seen word types predicts no such gain.
This targets generalization to unseen forms instead of
reassigning markers among repeated forms. Check prior tests
for duplication and validate full-size serialization on owned
records before opening any newly registered TRAIN inputs.

The five-hour figure was unavailable.
