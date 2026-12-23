# E1264 — Word-pair attestation leaves fixed-inventory line order unresolved

4 November 2026. Cycle 38 block 5. Freeze `cda0f60579`.
Outcome `UNRESOLVED`, independent `AUDIT_PASS`.

## Plain-language account

We asked whether word pairs observed elsewhere predict the order of
words on a Voynich line. Every alternative kept the line's words,
the complete first and last words, and the first glyph, last glyph
and length at each position. That preserves the glyph junctions.
One rule favored observed ordered pairs, a second favored the
same pairs without direction, and a third gave every order equal
weight.

Both transcriptions had enough alternatives to compare. The
ordered and unordered rules gave slightly lower average scores than
equal weighting, with uncertainty ranges crossing zero. The three
rules remain unresolved under the frozen criterion. The result limits
the tested pair-attestation rules and leaves other types of word
ordering open.

Next check whether this exact ordering test detects a preference in
the paired historical edition. The earlier historical test concerned
order inside individual words, so it does not answer this question.

## Frozen evidence

| Measure | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Admitted lines | 670 | 1,467 |
| Lines with multiple orders / groups | 145 / 25 | 324 / 35 |
| Lines with differing pair weights / groups | 80 / 16 | 198 / 22 |
| Directed minus unordered, bits per line | −.00908 [−.04505, .03630] | −.00322 [−.02808, .02495] |
| Directed minus uniform | −.02011 [−.05942, .02161] | −.00695 [−.04725, .03501] |
| Unordered minus uniform | −.01103 [−.04420, .02179] | −.00373 [−.02849, .01991] |

No line exceeded the computational cap. The unordered pooled point
gains are +.00818 ZL and +.00619 IT. The registered comparison
weights physical groups equally. All ranges and immobile lines
remain preserved. The experiment supplies the actual words and
grouped boundaries. It tests their order independently of how the
words entered the line.

The auditor enumerated distinct slot-bin permutations, rebuilt
off-fold adjacency counts by subtraction, and independently checked
probabilities and resampling. Both receipts and output hashes were
verified. Four derived TRAIN frame passes are closed. The two views
are related and TRAIN has been used adaptively. No syntax, reading
or intermediate breakthrough is established.
