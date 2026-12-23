# E1309 — Earlier and later spelling bridges remain hard to distinguish

4 November 2026. Cycle 47 block 4. Freeze `7a7b135d83`.
Outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

We asked whether an intermediate spelling helps more when it
appears before the word we are predicting. For each pair, we
kept the earlier donor and target fixed. We matched words from
lines equally far before and after the target. The two models
gave the same reward for an intermediate spelling. They differed
only in which side of the target supplied it.

The later side scored a little better in ZL, and the earlier
side a little better in IT. Both ranges include zero. Neither
side reliably improved on the ordinary spelling model by itself.
The result leaves shared local spelling families and sequential
reuse compatible with the data. It gives no clear directional
support to the simple account in which earlier intermediates
facilitate later edits. Recorded line order and inscription
order may differ, and the donor always comes from the earlier
pool. This is a retrospective comparison on reused TRAIN.

The result meets no intermediate-breakthrough standard.
Close this exact comparison. Test the broader E1291 result,
which rewards any spelling one or two signs away beyond exact
repeats, using the visible tails alone. That result can be
compared with a separate prospective transport only if the
reduced training observation qualifies under a frozen rule.

## Frozen evidence

| EVA view | Original pairs | Matched pairs | Groups | Different bridge sets | Observed discordant |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL | 1,687 | 1,085 | 17 | 373 in 14 groups | 132 in 13 groups |
| IT | 13,087 | 11,366 | 32 | 6,333 in 28 groups | 1,692 in 25 groups |

| Contrast, bits per pair | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| AFTER minus BEFORE | +.01397 [−.03164, +.07152] | −.00354 [−.01539, +.00923] |
| BEFORE minus BASE | +.01287 [−.00635, +.03837] | +.00791 [−.00539, +.02355] |
| AFTER minus BASE | +.02684 [−.00558, +.07696] | +.00438 [−.01300, +.02303] |

The pooled primary gains were +.00799 and −.00100. Both views
passed support and computation gates. The primary intervals
failed both the directional and equivalence criteria. The
unmatched ledgers preserve identities for 602 and 1,721 pairs.

Fourteen checks and both preflights passed. An initial owned
fixture placed the same intermediate on both sides. Its
failure was preserved and the example corrected before
registration. Producer 13.13 seconds and audit 16.55 seconds.
Four derived TRAIN frame and eight numeric archive passes
closed. See [the protocol](../experiments/E1309_TARGET_SIDE_BRIDGE_PROTOCOL.md)
and the exposure and closure record.
