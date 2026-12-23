# E1860 — Known historical space removal is recoverable in matched trials

## In plain language

We deliberately removed one space between two words
in a known historical edition. The comparison word
was unchanged, had the same length, and also admitted
a possible split into familiar words. This made the
task harder than simply checking whether a split exists.

The independent fusion score picked the joined word
about 95% of the time. It also found the exact original
cut in more than 99% of its high-confidence predictions.
This validates the instrument for the controlled
known-text task. The true boundaries are available
because we removed them ourselves. None of this
validates a proposed space in Voynich. Next assess
whether the separate whole-word gain carries to
previously examined EVA pages.

## Frozen evidence

**KNOWN_SPACE_RECOVERY_FUSE**. Both forms support 123
page events. The unit is a matched two-option choice
within a page and at identical literal width.

| Form | Matched pairs | FUSE accuracy | FUSE − blind [range] | FUSE − SEQUENCE [range] | FUSE exact high-confidence cuts |
| --- | ---: | ---: | ---: | ---: | ---: |
| Abbreviated | 2,928 | .9548 | +.6982 [+.6183,+.7681] | +.3704 [+.2715,+.4777] | 2,919 / 2,921 |
| Expanded | 2,801 | .9474 | +.6667 [+.5915,+.7329] | +.2837 [+.1916,+.3853] | 2,791 / 2,795 |

All required score deletions and ranges pass.
SEQUENCE accuracy is .7312 and .7657. It correctly
places all high-confidence cuts in its smaller
accepted sets of 1,386 and 1,509. Both methods pass
the inverse criterion. Only FUSE passes the
classification decision against the other detector.
The accuracy numbers weight pages equally. Cut
correctness uses the reported accepted occurrence
counts.

The intervention uses known two-word pairs within
the edition's accepted runs. The comparison does
not assume a complete physical line. Both true
components were familiar outside the held fold.
Controls are matched unknown strings that could
also split into two familiar words. Results are
conditional on these selected candidates and one
edition in two related forms. No inference about
a historical Voynich boundary or language follows.

## Audit and closure

AUDIT_PASS, maximum delta 5.56e-16. Producer 30.06
seconds, auditor 21.77, under 327 MB. The first
invented score rounded extreme probabilities to
machine endpoints. It was preserved. Log-domain
scoring and a width-matched expanded fixture passed
before freeze. Four exact E013 derived passes closed.
No Voynich, raw historical, protected, images or
outside input. Freeze
4e90fe32d54de961cdca75e160e4cf104febd434.
[Protocol](../experiments/E1860_KNOWN_MISSING_SPACE_RECOVERY_PROTOCOL.md)
and closure.
