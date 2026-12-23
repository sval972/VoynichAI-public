# E1849 — Full-word final novelty extends to reused EVA pages

`VAL_EXPOSED_NEVER_TRAIN_DESIGN`

## In plain language

We checked whether unfamiliarity at line ends also
appears on the previously examined EVA pages the user
authorized for routine reuse. Those records have only
one spelling width. Before reading them, we verified
that matching this width alone still recovers the
effect on training pages.

On the reused pages, the chance of unfamiliarity
was about 14 percentage points higher at line ends
in ZL and 18 points higher in IT. This extends the
EVA-only comparison. The pages have been examined
before. The result does not independently confirm the
paired-width comparison or explain the source of the
pattern. The next TRAIN question was fixed before
either reused ledger opened.

## Frozen evidence

**REUSED_FINAL_NOVELTY_EXCESS**. All four bridge and
reuse gates pass. The fitting budget is 3,000 tokens.

| Panel | Scored lines / groups | Final | Same-width body | Gap [resample range] |
| --- | ---: | ---: | ---: | ---: |
| TRAIN ZL | 372 / 41 | .4714 | .2665 | +.2049 [+.1145,+.3085] |
| TRAIN IT | 917 / 43 | .4494 | .3003 | +.1492 [+.0889,+.2059] |
| Reused ZL | 167 / 16 | .4030 | .2673 | +.1357 [+.0377,+.2302] |
| Reused IT | 412 / 17 | .4160 | .2334 | +.1826 [+.0957,+.2503] |

All four gaps pass the .02 criterion after every one-group
deletion. Reused ZL has 307 admitted lines across 32
observed pages, of which 28 contribute scores. IT has
702 admitted lines across 33 observed pages, with 32
scored pages. All 17 authorized groups appear in each
original archive projection. Sixteen ZL groups contribute
matched lines. The paired-width TRAIN and historical
comparison remains E1847. The results supply neither
a recovered language nor independently confirmed meaning.

## Audit and closure

AUDIT_PASS, maximum delta 1.12e-16. Each phase wrote its
TRAIN bridge and fit receipt before reading either query
ledger. Two exact E008 TRAIN passes and four standing
reused EVA passes closed. The scope is exactly the
authorized 17 groups and 34 pages, with f57 excluded.
No raw transcription, actual reused first words, STA,
images, other VAL, FINAL, provider TEST or outside data.
An invented-only metadata-order refusal was corrected
before freeze and remains preserved. Freeze
a2cb64aebfab5b5ba2f43de3974ebc535a0ebb7a.
[Protocol](../experiments/E1849_REUSED_FINAL_NOVELTY_PROTOCOL.md)
and closure.
