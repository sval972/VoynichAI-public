# E1224 — Too few matched label and prose words to compare their spelling

## Plain language

We wanted to know whether one spelling model could serve short
label-format records and running text on the same manuscript pages.
We used previously audited training records and matched words by
page and exact grouped length. This controlled the page and length
mix before any prediction was scored.

The matching left only 13 effective words per role in ZL and 16
in IT, short of the preset minimum of 60 in each. There were also
too few groups and glyph targets. We stopped before fitting or
scoring. The result leaves shared spelling across formats untested.
It does not establish what the labels mean or what they refer to.
The next manuscript comparison will use the larger running-text
cohort to measure how well the existing models locate individual
spaces when the spaces are hidden.

## Frozen outcome

Freeze `19dd93bdbf`, `UNASSESSABLE_SUPPORT`, independent `AUDIT_PASS`.
Within each matching page-length stratum, both roles receive total
weight equal to the smaller role count. The gate required 60 effective
words and 200 effective target glyphs per role, and eight physical
groups with at least three effective words per role in each witness.

| Witness | Effective words per role | Effective glyph targets per role | Matched groups | Groups with at least three |
| --- | ---: | ---: | ---: | ---: |
| ZL | 13 | 48 | 2 | 1 |
| IT | 16 | 61 | 3 | 1 |

The exact role definitions, exclusions and matching rules are
closed. These role tags are transcription metadata, with no
verification of a physical name role. A fixture initially failed
because its absent role counted differently as a missing dictionary
key and as zero. The correction and four passing checks preceded
the frozen archive pass. The original fixture log remains.

Both phases reproduced the exact weights and matching identities.
Producer .53 s, auditor 1.05 s. Four sealed TRAIN incidence archive
passes closed. No role scores, new physical images, raw text or
protected source used. See the
[protocol](../experiments/E1224_MATCHED_LABEL_PROSE_SPELLING_PROTOCOL.md),
results and closure.
