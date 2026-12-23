# E2182. The two earlier words cannot supply a majority of replacement signs

## Plain-language summary

About three quarters of the recorded one-symbol changes use a
sign absent from the word in between. We tested whether that
conclusion could be an artifact of how matched lines were read.
For each matched line we allowed either complete recorded
version and calculated the largest share of changes that could
literally borrow their new sign from either earlier same-role
word.

Even under the most favorable line choices, those two words
can supply the new sign for at most 23.8% and 29.0% of the
recorded variants in the two original transcriptions. The
ceilings stay below 27% when the three words are within one
line. This rules out those two words as literal sources for
most changes in this scope. It leaves other sources and the
reason for the related spellings open.

## Exact result

Each original view keeps its literal page, original same-role
tape and word positions. A qualifying event changes one typed
sign when the first and third shape agree and the middle
shape differs. On matched complete lines either intact
recording is allowed, including changed markers or spelling
widths at the same indexed positions. Any line not matching
these geometry requirements stays in its original reading.
Counts and denominators follow each coherent assignment.

| Scope | Possible variant counts | Largest middle-only share | Largest either-word share | Maximum twice eligible minus variants |
| --- | ---: | ---: | ---: | ---: |
| ZL, all | 62–65 | 5/21 (23.81%) | 5/21 (23.81%) | −33 |
| IT, all | 168–173 | 43/169 (25.44%) | 49/169 (28.99%) | −71 |
| ZL, within line | 34–37 | 9/35 (25.71%) | 9/35 (25.71%) | −17 |
| IT, within line | 86–89 | 20/87 (22.99%) | 23/87 (26.44%) | −41 |

The last column independently verifies the majority bound
for borrowing from either word. All support gates pass. The
complete all-window rosters include 4,514 and 12,121 original
windows, and 143 changed aligned lines in 30 groups.
The original corners replay E2181: 15/64 and 42/170 for the
middle, 15/64 and 48/170 for either earlier word.

Integer weighted objectives verify each exact maximum and
its attainment with positive denominators. On small actual
graphs a separate check enumerated coherent line choices
directly. Each ratio may attain its maximum at a different
assignment. Sign presence indicates availability. The share
is a ceiling for a stated literal source and does not estimate
the actual frequency of copying.

## Audit and next question

Classify LITERAL_TWO_WORD_MAJORITY_EXCLUDED. Both exact strict
E008 phases close. The reverse line-elimination audit yields
byte-identical output. Independent readback reconstructed
counts, all support and exact rational certificates. Phase
compute was 9.12 and 8.91 seconds. No protected data entered.
This is a robust restriction on the specified source words
with no certified intermediate breakthrough, provenance of
other signs, or established reading.

Next test whether the core signs of an earlier word tend to
survive a change to its opening q or closing y marker, beyond
what the exact observed target-shape page inventory predicts.

[Protocol](../experiments/E2182_LITERAL_DONOR_CEILING_PROTOCOL.md) ·
Closure
