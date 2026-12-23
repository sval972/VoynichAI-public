# E1273 — Same-glyph spacing disputes concern adding or omitting cuts

## Plain language

We asked whether two transcriptions place a disputed space close
together when they record the same glyphs. The proposed comparison
required one cut from each transcription between the nearest cuts
they both agree on. We expected to compare the observed distance
with distances from a spelling model.

The audit found zero cases of that kind. For every one of the
52 disputed lines, all the cuts in one transcription also appear
in the other. In 50 lines the difference is one extra cut. The
other two differ by two cuts. Because the test had no eligible
cases, it produced no distance score. The result shifts the
physical question from where a cut was placed to whether a
specific recorded cut corresponds to a visible gap.

## Frozen evidence

Freeze `24744cffce`. `UNASSESSABLE_DISPLACEMENT_SUPPORT` and
independent `AUDIT_PASS`. Rebuilt all 470 exact same-glyph pairs
and 52 disputed lines across 22 physical groups and 33 pages.
Each disputed line has exactly one span containing exclusive
cuts between adjacent common anchors. All 52 spans have exclusive
cuts on just one side.

| Exclusive cuts in span, ZL / IT | Spans |
| --- | ---: |
| 0 / 1 | 41 |
| 1 / 0 | 9 |
| 2 / 0 | 1 |
| 0 / 2 | 1 |

There were zero eligible relocations. The minimum was ten spans
in six groups. Each fold had 291–361 eligible fitting lines, but
no spelling model was fit and no distance expectation or bootstrap
result was produced. The one-sided pattern is a descriptive count
from the audited geometry. It applies to the selected, strictly
admitted lines with exact agreement on the grouped glyph stream.
The witnesses share a manuscript and may share transcription
conventions. The counts do not establish an actual space, a
transcription error rate, a language or an intermediate breakthrough.

Five owned checks and both real metadata preflights passed.
Four exact derived TRAIN frame passes closed. Producer .43 seconds,
auditor .37. No manuscript image was opened. A distinct next
study can select cases with a single extra cut in each witness
using literal page identities and source-history checks, with
common-cut and common-noncut controls and an unresolved outcome.
Earlier image closures remain in force. See
[protocol](../experiments/E1273_DISPUTED_CUT_DISTANCE_PROTOCOL.md)
and closure.
