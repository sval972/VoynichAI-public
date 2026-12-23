# E1897 - Spelling locates known cuts when one word is unfamiliar

## In plain language

We deliberately removed one space per example from an edited
historical text. The models were told that a cut existed and asked
to locate it. In the main test, one of the original words was
unseen on the fitting pages. Each model could consider the same
cut positions and used the same information about word widths.

Independent spelling chose the right cut about 89–91% of the time.
Word widths alone managed about 20–21%. Adding a familiar-word
inventory to the spelling model gave slightly worse forecasts,
with the expected advantage of independent spelling falling short
of the preset margin in the abbreviated form. Adding the usual
proper-fragment orientation also made the forecasts worse.

This shows that the source word need not be in the familiar
inventory for this conditional test to work. The next question is
whether a spelling-based method can detect removed spaces at all
when intact candidates are possible and one source word is unseen.

## Frozen comparison

Each form supports 123 held page events. The primary cohort has
13,346 abbreviated and 12,886 expanded cut cases. Every included
case had at least two possible cuts, and both true widths were
supported in the fitting archive. The full concatenation was unseen.
No model was given the identities or novelty of the true pieces.

| Model | Abbreviated cut accuracy | Expanded cut accuracy |
|---|---:|---:|
| WIDTH | .20214 | .21041 |
| SPELL | .90581 | .89316 |
| WHOLE with spelling | .90335 | .88971 |
| NORMAL with spelling | .88651 | .86797 |
| SWAP with spelling | .90317 | .89016 |

| Score comparison | Abbreviated | Expanded |
|---|---:|---:|
| SPELL minus WIDTH | +2.32436 [2.26181, 2.38905] | +2.19230 [2.13123, 2.25194] |
| SPELL minus WHOLE | +.01719 [.01306, .02161] | +.02729 [.02062, .03425] |
| NORMAL minus SPELL | -.11208 [-.13169, -.09429] | -.14655 [-.16673, -.12612] |
| NORMAL minus SWAP | -.10101 [-.12309, -.08046] | -.13147 [-.15483, -.10765] |

All means weight page events equally. Score uses bits per true cut.
SPELL minus WIDTH passes in both forms. SPELL minus WHOLE clears
the .025 margin and every deletion in expanded only. Neither primary
conjunction passes. The frozen outcome is **UNSEEN_PIECE_CUT_OPEN**.

The secondary both-unseen cohorts contain 1,646 and 1,521 cases.
SPELL accuracy drops to .73645 and .74036 and remains above WIDTH.
The WHOLE and SPELL posteriors agree there. This means no eligible
cut in these observed strings benefited from two fitted whole
pieces in the WHOLE component. The both-familiar cohorts have
32,172 and 32,789 cases. WHOLE accuracy reaches .99838 and .99788.

The two forms come from the same scholarly edition. The score
assumes one known removal and no sign edits. It does not test
whether any cut exists or identify a Voynich space.

## Audit and closure

Independent AUDIT_PASS, maximum difference 8.88e-16.
Producer 61.8 seconds and auditor 155.0, both below 433 MiB.
Verified the two source journals, outputs and all fold and panel
counts. Four historical passes closed. No manuscript or protected
data was used.
[Protocol](../experiments/E1897_UNSEEN_PIECE_CUT_PROTOCOL.md)
and closure.
