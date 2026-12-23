# E1267 — Fixed near-edge matching leaves line order unresolved

4 November 2026. Cycle 39 block 3. Freeze `e6cf713ed0`.
Outcome `UNRESOLVED`, independent `AUDIT_PASS`.

## Plain-language account

We asked whether a simple preference for matching glyphs just inside
neighboring word edges could help predict order. Every alternative
kept the same words, the first and last words, the lengths at each
position, and the glyphs at each junction. We compared a rule that
increases inner-glyph matches, a rule that decreases them, and
independence. All three retain exactly the same individual glyph
probabilities on each side of the junction.

Neither the match nor the avoidance rule reliably improved on
independence. The match rule had slightly lower average scores in
both transcriptions, and the uncertainty ranges include zero. The
result leaves this particular matching mechanism unresolved. It
does not establish how the manuscript's words were formed.

Next check whether verified neighboring lines supply a distinct
boundary test. One candidate is whether the preceding line's ending
helps predict the second glyph of the next line's first word when
its first glyph is supplied. Review the earlier onset and repeat
tests before selecting that question.

## Frozen evidence

| Contrast, bits per line | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Match minus avoidance | .01658 [−.08804, .09632] | −.05852 [−.19577, .05447] |
| Match minus independent | −.00290 [−.05673, .03386] | −.03574 [−.09960, .01737] |
| Avoidance minus independent | −.01948 [−.06362, .03272] | .02278 [−.03751, .09655] |
| Mutable lines / groups | 145 / 25 | 324 / 35 |
| Lines with varying interaction weights / groups | 90 / 21 | 224 / 34 |

Both support gates passed and no line hit the cap. The interaction
term is centered under the independent law so neither marginal
changes. It increases or decreases exact inner-glyph equality
before conditioning on the permitted line orders. The test scores
those complete orders with the interaction strength fixed in advance.

The audit independently rebuilt the fits, centering and allowable
orders. The exact probabilities and resampling results agree within
rounding. Both receipts and output hashes were verified. Four exact
derived TRAIN frame passes are closed. The two transcriptions are
related and TRAIN has been used adaptively. No intermediate
breakthrough is certified.
