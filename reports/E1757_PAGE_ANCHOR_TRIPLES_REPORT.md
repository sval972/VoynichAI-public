# E1757 — One and four page anchors both predict too many triples

## In plain language

We compared two page models that preserve the original chance
of each spelling. One gives a boost to one favored spelling
and the other spreads the boost across four. We first allowed
any setting that reproduces the observed rate of two matching
words on different lines. We then checked how often each model
would produce three matches on three separate lines.

Even the four-anchor model predicts more than three times the
observed three-way match rate. The one-anchor model predicts
more again. This shows that matching pairs is insufficient
for these specific page mechanisms. The next test will
derive a lower bound for any number of independent anchors
with unequal weights, without reopening the manuscript archive.

## Conditional evidence

BOTH_TRIPLE_INADEQUATE. Both views reproduce exactly 68,569
eligible pairs with 1,696 hits, and 1,495,145 triples with
1,985 hits, in 36 groups with triple opportunities. The
observed equal-group pair rate is .033702 and the triple
rate is .000684. Margins are .002 and .00025 respectively.

| View | ONE triple interval at matched pairs | FOUR triple interval at matched pairs |
| --- | ---: | ---: |
| ZL | .003850–.004878 | .002474–.002525 |
| IT | .003481–.004484 | .002349–.002948 |

ONE overshoots triples in both complete views and every
one-group deletion. FOUR also overshoots all IT scenarios.
In ZL, FOUR overshoots the 21 scenarios that have sufficient
pair capacity, including the full view. Its pair cap fails
on the other 16. The point decisions survive the numerical
stability guard. No independent use of the two transcriptions
is implied because the observed aligned slots are identical.

The law conditions on both witnesses' common familiar
stock and the same line role and i class. It supplies no
historical order or semantic evidence. No intermediate
breakthrough is certified.

AUDIT_PASS, maximum delta 3.331e−16. Incremental integer
counts agree with independent elementary-symmetric counts.
Producer 13.13 s and auditor 24.88 s, both under 118 MB.
Two exact E008 TRAIN passes closed. No protected access.
[Protocol](../experiments/E1757_PAGE_ANCHOR_TRIPLES_PROTOCOL.md)
and closure.
