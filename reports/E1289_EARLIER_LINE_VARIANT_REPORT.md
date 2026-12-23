# E1289 — The earlier-line prediction test stopped at geometry

## Plain language

The study asked whether words on the immediately preceding
line help predict similar spellings better than words on the
line two back. Both prediction rules were to use only donor
words from earlier lines, with the target length and preceding
glyph supplied to every rule.

The eligibility check found zero three-line sequences under
the combined source-index and locus-number rule in either
transcription. We stopped before calculating prediction scores.
We should have used the project's audited predecessor links
from the start. E1212 previously counted 70 and 744 three-line
chains under those verified links. Those chains use a different
eligibility definition. The frozen zero result remains in place.

The next candidate should compare one verified predecessor
with a pooled earlier-page reference, excluding the actual
predecessor and the target line from that pool. This addresses
whether the immediately previous line adds information beyond
earlier vocabulary on the page.

## Frozen outcome

Freeze `75e8059d6d`. `UNASSESSABLE_EARLIER_LINE_SUPPORT`,
independent `AUDIT_PASS`. E1198's 670 ZL and 1,467 IT admitted
line identities and event hashes reconciled. Both phases
returned zero eligible triples, targets and groups. No
likelihoods, scores or bootstrap intervals were calculated.
The four owned checks passed, including exhaustive scoring
and normalization on invented words. Native producer 1.31 s,
auditor 0.83 s.

Four derived TRAIN frame and eight numeric archive passes
closed. The calculation supplies no new evidence for or
against cross-line spelling effects. No intermediate
breakthrough or reading follows.

See [the protocol](../experiments/E1289_EARLIER_LINE_VARIANT_PROTOCOL.md),
[the E1212 geometry result](E1212_CROSSLINE_TERMINAL_DONOR_REPORT.md)
and the closure.
